"""Freeze a study, authorize pairs explicitly, and preserve every scheduled cell."""

import dataclasses
import datetime as dt
import json
import os
import random
import tempfile
from pathlib import Path

from ..budget import BudgetStop
from ..contracts import Task, file_hash
from ..data import prepare
from ..execution.runner import DockerRunner
from ..live import controller_versions, source_identity
from ..provider import ProviderSettings, verify_funding
from .run import execute


def freeze(data, references, destination, *, revision, compatibility):
    data, references, destination = Path(data).resolve(), Path(references), Path(destination)
    if destination.exists():
        raise ValueError("benchmark manifest already exists")
    refs = json.loads(references.read_text())
    if set(refs) != {"T1", "T2", "T3", "T4", "T5"} or not all(
        refs[t][m]["passed"] for t in refs for m in ("dummy", "linear")
    ):
        raise ValueError("all ten fixed reference preflights must pass")
    evidence = [Path(p).resolve() for p in compatibility]
    models = [json.loads((p / "summary.json").read_text()) for p in evidence if (p / "summary.json").exists()]
    ready = {r["task"]["mode"] for r in models if r["application_success"]}
    probe = [
        json.loads((p / "compatibility.json").read_text()) for p in evidence if (p / "compatibility.json").exists()
    ]
    ready_for_formal = ready == {"single", "multi"} and any(p.get("completed") for p in probe)
    tasks = {}
    for identity in sorted(refs):
        path = data / identity / "task.json"
        task = Task.load(path)
        if task.limits.total_tokens != 200000 or task.limits.stage_tokens != 32000:
            raise ValueError("formal runs require the common 200K/32K token policy")
        image = DockerRunner(task.image, task.limits).preflight()
        if refs[identity]["linear"]["image"] != image:
            raise ValueError("reference image changed")
        task = dataclasses.replace(task, image=image)
        with tempfile.TemporaryDirectory(prefix="edma5-freeze-") as scratch:
            split = prepare(task, Path(scratch))["protocol"]["id"]
        if split != refs[identity]["linear"]["split_sha256"]:
            raise ValueError("reference split differs from frozen task")
        tasks[identity] = {
            "task_path": str(path),
            "configuration": dataclasses.asdict(task),
            "files": {
                str(p.resolve()): file_hash(p)
                for p in path.parent.iterdir()
                if p.is_file() and p.suffix in {".csv", ".json", ".npy"}
            },
            "split_sha256": split,
        }
    runs, pairs = [], []
    rng = random.Random(42)
    for repeat in range(1, 4):
        for task in sorted(tasks):
            order = ["single", "multi"] if repeat == 1 else ["multi", "single"]
            if repeat == 3:
                order = rng.sample(["single", "multi"], 2)
            cells = [
                {"task": task, "repeat": repeat, "mode": mode, "run_id": f"{task}-r{repeat}-{mode}"} for mode in order
            ]
            runs.extend(cells)
            pairs.append({"pair_id": f"{task}-r{repeat}", "run_ids": [c["run_id"] for c in cells]})
    record = {
        "study": "edma5",
        "protocol_version": 1,
        "frozen_version": revision,
        "source_sha256": source_identity(),
        "provider": ProviderSettings(model="glm-4.6v").public(),
        "controller_versions": controller_versions(),
        "tasks": tasks,
        "runs": runs,
        "pairs": pairs,
        "reference_sha256": file_hash(references),
        "reference_path": str(references.resolve()),
        "compatibility_evidence": {
            str(p): {str(f.relative_to(p)): file_hash(f) for f in p.glob("*.json")} for p in evidence
        },
        "ready_for_formal": ready_for_formal,
        "authorization": "pending final user confirmation; freezing does not authorize requests",
        "minimum_pair_admission_tokens": 400000,
        "maximum_formal_tokens": 6000000,
        "interpretation": (
            "Five development-unseen tasks; fixed model/training seeds, three independent LLM runs per group"
        ),
        "no_cross_task_predictive_score_average": True,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x") as f:
        json.dump(record, f, indent=2)
    return {
        "runs": len(runs),
        "pairs": len(pairs),
        "ready_for_formal": ready_for_formal,
        "manifest_sha256": file_hash(destination),
    }


def authorize(ledger, manifest_path, funding_path):
    manifest_path = Path(manifest_path)
    manifest = json.loads(manifest_path.read_text())
    funding = json.loads(Path(funding_path).read_text())
    total = funding["authorized_study_tokens"]
    verify_funding(funding_path, required_tokens=total, model="glm-4.6v")
    if not funding.get("formal_approved") or not manifest.get("ready_for_formal"):
        raise BudgetStop("formal_approval_or_compatibility_not_ready")
    if type(total) is not int or not ledger.caps["smoke"] + 400000 <= total <= 6200000:
        raise ValueError("formal authorization must cover compatibility and at least one complete pair")
    caps = {"smoke": ledger.caps["smoke"], "pilot": total - ledger.caps["smoke"]}
    with ledger.locked() as state:
        if state.get("formal_approved"):
            raise BudgetStop("study_already_authorized")
        state.setdefault("authorization_changes", []).append(
            {
                "previous": ledger.caps,
                "approved": caps,
                "at": dt.datetime.now(dt.timezone.utc).isoformat(),
                "basis": "explicit final study authorization",
            }
        )
        state.update(authorization=caps, formal_approved=True, manifest_sha256=file_hash(manifest_path))
    ledger.caps, ledger.total_cap = caps, total
    return {"authorization": caps, "manifest_sha256": file_hash(manifest_path)}


async def run_next_pair(manifest_path, run_root, funding_path, ledger):
    manifest_path, run_root = Path(manifest_path), Path(run_root).resolve()
    manifest = json.loads(manifest_path.read_text())
    if not manifest.get("ready_for_formal") or manifest["source_sha256"] != source_identity():
        raise ValueError("compatibility incomplete or frozen implementation changed")
    if manifest["provider"] != ProviderSettings(model="glm-4.6v").public():
        raise ValueError("frozen provider settings changed")
    if manifest["controller_versions"] != controller_versions():
        raise ValueError("frozen controller versions changed")
    for task in manifest["tasks"].values():
        if any(file_hash(Path(p)) != h for p, h in task["files"].items()):
            raise ValueError("frozen input changed")
    verify_funding(funding_path, required_tokens=ledger.total_cap, model="glm-4.6v")
    with ledger.locked() as state:
        if state.get("active_pair"):
            raise BudgetStop("previous_pair_requires_integrity_review; no automatic rerun")
        next_pair = next((p for p in manifest["pairs"] if p["pair_id"] not in state["pairs"]), None)
    if not next_pair:
        return {"status": "all_scheduled_pairs_finished"}
    identities = [str(run_root / r) for r in next_pair["run_ids"]]
    if any(Path(p).exists() for p in identities):
        raise ValueError("scheduled output exists; retain evidence and investigate")
    credential = os.environ.pop("OPENCOLLAB_API_KEY", "")
    if not credential:
        raise ValueError("local provider credential is absent; no pair was started")
    ledger.start_pair(next_pair["pair_id"], identities, file_hash(manifest_path))
    run_root.mkdir(parents=True, exist_ok=True)
    results = []
    for run_id in next_pair["run_ids"]:
        cell = next(c for c in manifest["runs"] if c["run_id"] == run_id)
        frozen = manifest["tasks"][cell["task"]]
        task = Task.load(Path(frozen["task_path"]))
        task.mode = cell["mode"]
        if DockerRunner(task.image, task.limits).preflight() != frozen["configuration"]["image"]:
            raise ValueError("frozen worker image changed")
        # Keep the pair credential only in trusted host memory. Each transport
        # consumes its environment copy before any Agent/candidate execution.
        os.environ["OPENCOLLAB_API_KEY"] = credential
        try:
            result = await execute(
                task,
                run_root / run_id,
                funding_path,
                ledger,
                phase="pilot",
                metadata={
                    **cell,
                    "frozen_version": manifest["frozen_version"],
                    "benchmark_manifest_sha256": file_hash(manifest_path),
                    "expected_split_sha256": frozen["split_sha256"],
                    "benchmark_input_csv": task.csv,
                },
            )
        finally:
            os.environ.pop("OPENCOLLAB_API_KEY", None)
        usage = ledger.snapshot(str(run_root / run_id))
        if any(c["status"] != "settled" for c in usage["calls"]):
            raise BudgetStop("unknown_provider_usage; pause study for user review")
        if result["stop_reason"].startswith("workflow_error") or "infrastructure" in result["stop_reason"]:
            raise BudgetStop("infrastructure_failure; preserve pair and await user review")
        protocol = json.loads((run_root / run_id / "private-data/protocol.json").read_text())
        if protocol["id"] != frozen["split_sha256"]:
            raise BudgetStop("split_integrity_failure; pause entire study")
        if result["application_success"]:
            from .delivery import external_delivery

            result["external_adapter"] = external_delivery(run_root / run_id, cell["task"], task.csv)
        ledger.finish_run(str(run_root / run_id), "completed" if result["application_success"] else "failed")
        results.append(result)
    return {"pair": next_pair["pair_id"], "runs": results}
