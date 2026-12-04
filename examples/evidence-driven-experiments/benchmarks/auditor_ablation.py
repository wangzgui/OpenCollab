"""Frozen paired Auditor ablation; no API is called when this module is imported."""

import argparse
import asyncio
import csv
import dataclasses
import datetime as dt
import json
import os
import random
import tempfile
from pathlib import Path

from edma.ablation_ledger import AblationLedger
from edma.agents import EXECUTOR, PLANNER
from edma.budget import BudgetStop
from edma.contracts import Limits, Task, digest, file_hash
from edma.data import prepare
from edma.evaluation.delivery import external_delivery
from edma.execution.runner import DockerRunner
from edma.live import controller_versions, safe_cli_error, source_identity
from edma.memory import Repository
from edma.provider import ProviderSettings, create_transport, verify_funding
from edma.workflow import run_with_opencollab

FRAMEWORK = "0d041faca476124d27f9e1d8ce9090decbfc166b"
POOL = 40000


def write(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def load_task(frozen, group):
    return Task(**dict(frozen["configuration"], limits=Limits(
        **frozen["configuration"]["limits"]), audit_policy="required" if group == "full" else "deterministic_ablation"))


def preflight(original, destination, historical_csv):
    original = json.loads(Path(original).read_text())
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    tasks = {}
    for name, frozen in original["tasks"].items():
        task = Task.load(Path(frozen["task_path"]))
        image = DockerRunner(task.image, task.limits).preflight()
        task = dataclasses.replace(task, image=image, mode="multi")
        assert dataclasses.asdict(task) == dict(frozen["configuration"], mode="multi")
        assert all(file_hash(Path(p)) == h for p, h in frozen["files"].items())
        with tempfile.TemporaryDirectory(prefix="ablation-split-") as scratch:
            assert prepare(task, Path(scratch))["protocol"]["id"] == frozen["split_sha256"]
        task.limits.total_tokens = 100000
        tasks[name] = {**frozen, "configuration": dataclasses.asdict(task)}
    with Path(historical_csv).open(newline="") as stream:
        historic = [r for r in csv.DictReader(stream) if r["mode"] == "multi"]
    assert len(historic) == 15
    write(destination / "historical-comparability.json", {
        "candidate_runs": [{k: r.get(k) for k in ("task", "repeat", "run_id", "source_sha256", "frozen_version")}
                           for r in historic],
        "decision": "Not reused as the formal Full cohort",
        "matching": ["GLM-4.6V settings", "Planner/Executor prompt source", "data and splits",
                     "Runner/Validator/image"],
        "material_differences": ["200K historical versus newly authorized 100K run cap",
                                 "new common non-transferable 40K Auditor pool / 60K research pool"],
        "original_full_runs_and_infrastructure_replacements": "Retained as historical background only",
    })
    runs = []
    rng = random.Random(42)
    for repeat in range(1, 4):
        for name in sorted(tasks):
            order = ["full", "no-audit"] if repeat == 1 else ["no-audit", "full"]
            if repeat == 3:
                order = rng.sample(order, 2)
            runs.extend({"task": name, "repeat": repeat, "group": group,
                         "run_id": f"{name}-r{repeat}-{group}"} for group in order)
    write(destination / "protocol-proposed.json", {
        "study": "auditor-ablation", "framework_commit": FRAMEWORK, "tasks": tasks, "runs": runs,
        "provider": ProviderSettings(model="glm-4.6v").public(),
        "source_sha256": source_identity(), "controller_versions": controller_versions(),
        "planner_prompt_sha256": digest(PLANNER), "executor_prompt_sha256": digest(EXECUTOR),
        "audit_pool": POOL, "research_pool": 60000, "per_run_tokens": 100000,
        "authorized_increment": 3150000, "phase_caps": AblationLedger.CAPS,
        "historical_cumulative_tokens": 3028005, "cumulative_upper": 6178005,
        "only_treatment": "LLM Auditor called versus deterministic-only acceptance; no substitute self-review",
        "unknown_usage_policy": "Full reservation retained; no model fallback or cash; pause on unresolved usage",
        "no_retries_of_scientific_or_model_failures": True,
        "post_review": "Blinded equal-material review after all runs; no feedback into completed runs",
    })


def freeze(root, revision):
    root = Path(root)
    proposed = json.loads((root / "protocol-proposed.json").read_text())
    if proposed["source_sha256"] != source_identity():
        raise ValueError("source changed after preflight; repeat offline preflight before freeze")
    smoke_ids = json.loads((root / "smoke-ready.json").read_text())
    for group in ("full", "no-audit"):
        result = json.loads((root / "runs" / smoke_ids[group] / "summary.json").read_text())
        if not result["application_success"]:
            raise BudgetStop("both_real_workflow_smokes_must_deliver_before_formal_freeze")
    if not revision:
        raise ValueError("a frozen code revision is required")
    write(root / "protocol-frozen.json", dict(proposed, revision=revision,
                                              harness_sha256=file_hash(Path(__file__))))


async def execute(task, output, root, ledger, funding_path, secret, *, phase, pool, metadata):
    settings = ProviderSettings(model="glm-4.6v")
    funding = verify_funding(funding_path, required_tokens=3150000, model=settings.model)
    # Real native model client is supplied by the original framework, never a custom HTTP rewrite.
    runner = DockerRunner(task.image, task.limits)
    task.image = runner.preflight()
    with tempfile.TemporaryDirectory(prefix="auditor-ablation-provider-") as workspace:
        os.environ["OPENCOLLAB_API_KEY"] = secret
        transport_ceiling = min(25000, task.limits.total_tokens) if phase == "smoke" else task.limits.total_tokens
        transport = create_transport(settings, workspace, ledger, phase, str(output),
                                     transport_ceiling, task.limits.max_cost)
        transport.max_calls = task.limits.max_steps * task.limits.max_experiments
        transport.authorized_until = funding["valid_until"]
        config = {"study": "auditor-ablation", "provider": settings.public(), "organization": task.mode,
                  "source_sha256": source_identity(), "controller_versions": controller_versions(),
                  "image_id": task.image, "data_sha256": file_hash(Path(task.csv)),
                  "effective_configuration": transport.effective_configuration,
                  "physical_transport_ceiling": transport_ceiling,
                  "role_envelopes": {"audit": pool, "research": task.limits.total_tokens - pool}, **metadata}
        try:
            _, report = await run_with_opencollab(task, output, llm=transport, pricing=settings.pricing,
                runner=runner, model_settings=settings, run_metadata=config, audit_token_pool=pool)
            if phase == "pilot":
                delivery = external_delivery(output, metadata["task"], task.csv)
                report = dict(report, benchmark_external_delivery=delivery,
                              application_success=bool(report["application_success"] and (
                                  not delivery.get("required") or delivery.get("passed"))))
            return report
        finally:
            await transport.close()
            if (output / "registry.json").exists():
                repo = Repository(output, create=False)
                repo.publish("provider-usage-final.json", ledger.snapshot(str(output)))
                transport.boundary.scan(output)


async def run(root, historical_ledger, funding, smoke_task=None, smoke_suffix="", smoke_group="both"):
    root = Path(root)
    ledger = AblationLedger(root / "ledger.json", historical_ledger)
    secret = os.environ.pop("OPENCOLLAB_API_KEY", "")
    if not secret:
        raise ValueError("protected local model credential is absent")
    protocol = json.loads((root / ("protocol-proposed.json" if smoke_task else "protocol-frozen.json")).read_text())
    if protocol["source_sha256"] != source_identity():
        raise ValueError("source changed after freeze")
    if not smoke_task and protocol.get("harness_sha256") != file_hash(Path(__file__)):
        raise ValueError("study runner changed after freeze")
    import opencollab

    if not str(Path(opencollab.__file__).resolve()).startswith("/root/.cache/c1-production-20261203/before-clean/"):
        raise ValueError("this execution requires the verified original framework checkout")
    (root / "runs").mkdir(exist_ok=True)
    if smoke_task:
        if any(c in smoke_suffix for c in ("/", "\\", ".")):
            raise ValueError("invalid Smoke identity suffix")
        groups = ("full", "no-audit") if smoke_group == "both" else (smoke_group,)
        cells = [{"group": group, "run_id": f"smoke-{group}{smoke_suffix}"} for group in groups]
    else:
        cells = protocol["runs"]
    for index, cell in enumerate(cells):
        output = root / "runs" / cell["run_id"]
        if output.exists():
            raise ValueError("attempt directory already exists; no silent reruns or overwrites")
        if not smoke_task and index % 2 == 0:
            # Sufficient cumulative authorization for ALL remaining formal cells, not just a partial pair.
            remaining = len(cells) - index
            charged = ledger.snapshot()["charged_or_reserved_tokens"]
            if charged + remaining * 100000 + 100000 > ledger.total_cap:
                raise BudgetStop("insufficient_complete_schedule_and_review_headroom")
        phase = "smoke" if smoke_task else "pilot"
        if smoke_task:
            task = Task.load(Path(smoke_task))
            task.mode = "multi"
            task.audit_policy = "required" if cell["group"] == "full" else "deterministic_ablation"
            task.limits.max_experiments = 1
            task.limits.total_tokens = 100000
            task.limits.stage_tokens = 32000
            pool = POOL
        else:
            frozen = protocol["tasks"][cell["task"]]
            if any(file_hash(Path(p)) != h for p, h in frozen["files"].items()):
                raise ValueError("frozen input identity changed")
            task = load_task(frozen, cell["group"])
            pool = POOL
        started = dt.datetime.now(dt.timezone.utc).isoformat()
        try:
            report = await execute(task, output, root, ledger, funding, secret, phase=phase, pool=pool,
                                   metadata={**cell, "frozen_version": protocol.get("revision"),
                                             "expected_split_sha256": protocol["tasks"][cell["task"]]["split_sha256"]
                                             if not smoke_task else None, "benchmark_input_csv": task.csv})
            state = {"success": report["application_success"], "stop_reason": report["stop_reason"]}
        except Exception as exc:
            state = {"success": False, "error": safe_cli_error(exc)}
            output.mkdir(parents=True, exist_ok=True)
        write(output / "study-outcome.json", {**cell, "started": started, **state})
        print(json.dumps({**cell, **state}), flush=True)
        if any(c["status"] in {"pending", "unreconciled"} for c in ledger.snapshot()["calls"]):
            raise BudgetStop("unknown_usage_retained_pause_for_reconciliation")
    if smoke_task:
        successful = {}
        for outcome in sorted((root / "runs").glob("smoke-*/study-outcome.json")):
            row = json.loads(outcome.read_text())
            if row["success"]:
                successful[row["group"]] = row["run_id"]
        if set(successful) == {"full", "no-audit"}:
            write(root / "smoke-ready.json", successful)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "smoke", "freeze", "run"])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--original", type=Path)
    parser.add_argument("--historical-csv", type=Path)
    parser.add_argument("--historical-ledger", type=Path)
    parser.add_argument("--funding", type=Path)
    parser.add_argument("--smoke-task", type=Path)
    parser.add_argument("--revision")
    parser.add_argument("--smoke-suffix", default="")
    parser.add_argument("--smoke-group", choices=["both", "full", "no-audit"], default="both")
    args = parser.parse_args()
    if args.command == "prepare":
        preflight(args.original, args.root, args.historical_csv)
    elif args.command == "freeze":
        freeze(args.root, args.revision)
    else:
        asyncio.run(run(args.root, args.historical_ledger, args.funding,
                        args.smoke_task if args.command == "smoke" else None, args.smoke_suffix, args.smoke_group))


if __name__ == "__main__":
    main()
