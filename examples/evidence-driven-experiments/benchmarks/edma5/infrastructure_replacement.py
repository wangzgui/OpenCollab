"""Post-hoc, once-only infrastructure replacements; the scientific app is unchanged.

This host harness appends three identities to the existing study ledger. It does
not run the original schedule again or expose original results to an Agent.
"""

import argparse
import asyncio
import contextlib
import contextvars
import dataclasses
import datetime as dt
import fcntl
import json
import os
import tempfile
from pathlib import Path

from edma.budget import BudgetStop
from edma.contracts import Task, file_hash
from edma.evaluation.delivery import external_delivery
from edma.evaluation.ledger import EvaluationLedger
from edma.execution.runner import DockerRunner
from edma.live import controller_versions, safe_cli_error, source_identity
from edma.memory import Repository
from edma.provider import ProviderSettings, create_transport, verify_funding
from edma.workflow import run_with_opencollab

ORIGINAL_IDS = ("T4-r1-multi", "T5-r1-single", "T5-r1-multi")
EXTRA_CAP = 600000
HISTORICAL_TOKENS = 2783674
CONNECTION_ERRORS = {"APIConnectionError", "APITimeoutError"}


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


class ReplacementLedger(EvaluationLedger):
    """Reuse native durable settlement, adding an atomic 600K authorization scope."""

    def __init__(self, path, manifest):
        self.manifest = manifest
        self._upper = contextvars.ContextVar("replacement_upper", default=None)
        super().__init__(Path(path), total=6200000, compatibility_cap=200000)

    @contextlib.contextmanager
    def locked(self):
        with super().locked() as state:
            upper = self._upper.get()
            if upper is not None:
                batch = state.get("replacement_batches", {}).get(self.manifest["batch_id"], {})
                active = state.get("active_pair") or {}
                scope = self._request.get()
                if (
                    not batch
                    or active.get("id") != self.manifest["batch_id"]
                    or not scope
                    or scope[0] != "pilot"
                    or scope[1] not in batch["runs"]
                    or batch["attempts"].get(scope[1]) != "started"
                ):
                    raise BudgetStop("replacement_request_not_authorized")
                extra = sum(c["charged_tokens"] for c in state["calls"] if c["run_id"] in batch["runs"])
                if extra + upper > EXTRA_CAP:
                    raise BudgetStop("replacement_600K_subcap")
            yield state

    def reserve(self, phase, run_id, ceiling, upper_tokens):
        token = self._upper.set(upper_tokens)
        try:
            return super().reserve(phase, run_id, ceiling, upper_tokens)
        finally:
            self._upper.reset(token)

    def admit(self, manifest_hash):
        identities = [str(Path(self.manifest["run_root"]) / r["run_id"]) for r in self.manifest["runs"]]
        with self.locked() as state:
            if state.get("active_pair") or self.manifest["batch_id"] in state.get("replacement_batches", {}):
                raise BudgetStop("replacement_batch_already_started_or_another_batch_active")
            if len(state["calls"]) != self.manifest["baseline_calls"]:
                raise BudgetStop("ledger_changed_since_replacement_freeze")
            spent = sum(c["charged_tokens"] for c in state["calls"])
            formal = sum(c["charged_tokens"] for c in state["calls"] if c["phase"] == "pilot")
            if (
                spent != HISTORICAL_TOKENS
                or spent + EXTRA_CAP > self.total_cap
                or formal + EXTRA_CAP > self.caps["pilot"]
            ):
                raise BudgetStop("replacement_or_global_authorization_insufficient")
            if any(c["status"] in {"pending", "unreconciled"} for c in state["calls"]):
                raise BudgetStop("unresolved_original_provider_charge")
            batch = {
                "id": self.manifest["batch_id"],
                "kind": "post_hoc_infrastructure_replacement",
                "runs": identities,
                "finished": {},
                "attempts": {},
                "reserved_ceiling": EXTRA_CAP,
                "manifest_sha256": manifest_hash,
                "baseline_tokens": spent,
            }
            state.setdefault("replacement_batches", {})[batch["id"]] = batch
            # The existing native request guard reads this field. Original pairs
            # remain untouched; this group is explicitly three post-hoc units.
            state["active_pair"] = batch

    def begin(self, run_id):
        with self.locked() as state:
            batch = state["replacement_batches"][self.manifest["batch_id"]]
            if run_id not in batch["runs"] or run_id in batch["attempts"] or Path(run_id).exists():
                raise BudgetStop("replacement_unit_already_attempted_or_not_authorized")
            batch["attempts"][run_id] = "started"
            state["active_pair"] = batch

    def finish(self, run_id, success):
        with self.locked() as state:
            batch = state["replacement_batches"][self.manifest["batch_id"]]
            if batch["attempts"].get(run_id) != "started" or run_id in batch["finished"]:
                raise BudgetStop("replacement_unit_is_not_an_unfinished_attempt")
            if any(c["status"] in {"pending", "unreconciled"} for c in state["calls"]):
                raise BudgetStop("unresolved_replacement_usage")
            batch["finished"][run_id] = "completed" if success else "failed"
            batch["attempts"][run_id] = "finished"
            state["active_pair"] = None if len(batch["finished"]) == 3 else batch


async def execute_scoped(task, output, funding_path, ledger, metadata):
    """Separate new funding coverage from cumulative request admission.

    The frozen evaluation.execute() requires current package balance to cover the
    entire historic allocation. It cannot express an incremental funding scope.
    Compose the existing native transport and unchanged scientific Workflow here;
    both receive the real 6.2M ledger. No quota proxy or transmission replacement.
    """
    settings = ProviderSettings(model="glm-4.6v")
    funding = verify_funding(funding_path, required_tokens=EXTRA_CAP, model=settings.model)
    output = Path(output).resolve()
    if output.exists():
        raise ValueError("immutable replacement output already exists")
    runner = DockerRunner(task.image, task.limits)
    task = dataclasses.replace(task, image=runner.preflight())
    configuration = {
        "study": "edma5",
        "provider": settings.public(),
        "funding": funding,
        "phase": "pilot",
        "source_sha256": source_identity(),
        "image_id": task.image,
        "data_sha256": file_hash(Path(task.csv)),
        "controller_versions": controller_versions(),
        "organization": task.mode,
        "organization_limits": {
            "shared_max_model_calls": task.limits.max_steps * task.limits.max_experiments,
            "single_session_max_steps": task.limits.max_steps * task.limits.max_experiments,
            "multi_session_max_steps": task.limits.max_steps,
            "multi_stage_tokens": task.limits.stage_tokens,
            "note": "Session structure and stage caps remain organizational differences",
        },
        **metadata,
    }
    with tempfile.TemporaryDirectory(prefix="edma5-replacement-provider-") as workspace:
        transport = create_transport(
            settings, workspace, ledger, "pilot", str(output), task.limits.total_tokens, task.limits.max_cost
        )
        transport.max_calls = task.limits.max_steps * task.limits.max_experiments
        transport.authorized_until = funding["valid_until"]
        configuration["effective_configuration"] = transport.effective_configuration
        try:
            return await run_with_opencollab(
                task,
                output,
                llm=transport,
                pricing=settings.pricing,
                runner=runner,
                model_settings=settings,
                run_metadata=configuration,
            )
        finally:
            await transport.close()
            if (output / "registry.json").exists():
                repository = Repository(output, create=False)
                repository.publish("provider-usage-final.json", ledger.snapshot(str(output)))
                transport.boundary.scan(output)


def retain_connection_unknowns(ledger, run_id, manifest_hash):
    with ledger.locked() as state:
        unknown = [c for c in state["calls"] if c["run_id"] == run_id and c["status"] in {"pending", "unreconciled"}]
        for call in unknown:
            if (
                call["status"] != "unreconciled"
                or call.get("error_type") not in CONNECTION_ERRORS
                or call.get("status_code") is not None
                or call.get("usage") is not None
                or call["charged_tokens"] != call["reserved_tokens"]
            ):
                raise BudgetStop("unknown_usage_outside_approved_connection_policy")
        for call in unknown:
            call.update(
                status="user_authorized_unknown",
                accounting_basis="Full reservation retained; actual usage unknown",
                replacement_manifest_sha256=manifest_hash,
            )
            state.setdefault("unknown_usage_reviews", []).append(
                {
                    "call_id": call["id"],
                    "charged_or_reserved_tokens": call["reserved_tokens"],
                    "actual_tokens": None,
                    "cash_charge_cny": None,
                    "source": "explicit infrastructure replacement authorization and prior standing policy",
                    "manifest_sha256": manifest_hash,
                }
            )
        return len(unknown)


def check_freeze(manifest):
    if manifest["source_sha256"] != source_identity() or manifest["controller_versions"] != controller_versions():
        raise ValueError("frozen scientific source or runtime changed")
    if manifest["provider"] != ProviderSettings(model="glm-4.6v").public():
        raise ValueError("frozen provider settings changed")
    if file_hash(Path(manifest["original_manifest_path"])) != manifest["original_manifest_sha256"]:
        raise ValueError("original manifest changed")
    for frozen in manifest["tasks"].values():
        if any(file_hash(Path(p)) != h for p, h in frozen["files"].items()):
            raise ValueError("frozen task input changed")


def load_frozen_task(cell, manifest):
    frozen = manifest["tasks"][cell["task"]]
    task = Task.load(Path(frozen["task_path"]))
    task.mode = cell["mode"]
    # The original task file names a tag; the original freeze and execute()
    # resolve it to an immutable image ID before comparing/running the task.
    image = DockerRunner(task.image, task.limits).preflight()
    task = dataclasses.replace(task, image=image)
    if dataclasses.asdict(task) != dict(frozen["configuration"], mode=cell["mode"]):
        raise ValueError("scientific task contract or worker image changed")
    return task


def prepare(
    original_manifest,
    ledger_path,
    funding_path,
    output,
    *,
    suffix="-infra-replacement",
    batch_id="edma5-infra-replacement-20261203",
    authorized=False,
):
    output = Path(output).resolve()
    original_path = Path(original_manifest).resolve()
    original = json.loads(original_path.read_text())
    ledger = json.loads(Path(ledger_path).read_text())
    assert len(ledger["calls"]) == 530 and len(ledger["pairs"]) == 15 and not ledger.get("active_pair")
    assert sum(c["charged_tokens"] for c in ledger["calls"]) == HISTORICAL_TOKENS
    assert all(len(p["finished"]) == 2 for p in ledger["pairs"].values())
    verify_funding(funding_path, required_tokens=EXTRA_CAP, model="glm-4.6v")
    cells = []
    for identity in ORIGINAL_IDS:
        cell = next(r for r in original["runs"] if r["run_id"] == identity)
        cells.append(
            {
                **cell,
                "original_run_id": identity,
                "run_id": identity + suffix,
                "run_kind": "post_hoc_infrastructure_replacement",
            }
        )
    manifest = {
        "study": "edma5-infrastructure-replacement",
        "batch_id": batch_id,
        "approved": authorized,
        "approved_by": "explicit user instruction" if authorized else None,
        "original_publication": "cbfff921",
        "frozen_version": original["frozen_version"],
        "original_manifest_path": str(original_path),
        "original_manifest_sha256": file_hash(original_path),
        "source_sha256": original["source_sha256"],
        "provider": original["provider"],
        "controller_versions": original["controller_versions"],
        "tasks": {k: original["tasks"][k] for k in ("T4", "T5")},
        "runs": cells,
        "run_root": str(output / "runs"),
        "baseline_tokens": HISTORICAL_TOKENS,
        "baseline_calls": 530,
        "additional_token_cap": EXTRA_CAP,
        "global_token_cap": 6200000,
        "per_run_token_cap": 200000,
        "maximum_attempts_per_unit": 1,
        "funding_scope": "GLM-4.6V dedicated package only; no generic or cash fallback",
        "unknown_usage_policy": "Retain full connection/timeout reservation; failed unit never retried",
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "agent_input_policy": "Frozen task inputs and new run memory only; no original results or histories",
        "analysis_policy": "A=original30 unchanged; B=27 originals+3 replacements; C=all33 costs",
    }
    check_freeze(manifest)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "manifest.json", manifest)
    write_json(output / "ledger-before.json", ledger)
    write_json(output / "funding-observation.json", json.loads(Path(funding_path).read_text()))
    return manifest


async def run(manifest_path, ledger_path, funding_path):
    manifest_path = Path(manifest_path).resolve()
    manifest = json.loads(manifest_path.read_text())
    check_freeze(manifest)
    if not manifest.get("approved") or tuple(r["original_run_id"] for r in manifest["runs"]) != ORIGINAL_IDS:
        raise BudgetStop("unapproved_replacement_manifest")
    verify_funding(funding_path, required_tokens=EXTRA_CAP, model="glm-4.6v")
    for cell in manifest["runs"]:
        load_frozen_task(cell, manifest)
    ledger = ReplacementLedger(ledger_path, manifest)
    credential = os.environ.pop("OPENCOLLAB_API_KEY", "")
    if not credential:
        raise BudgetStop("protected_local_credential_absent")
    events_path = manifest_path.parent / "events.jsonl"

    def event(kind, **fields):
        row = {"at": dt.datetime.now(dt.timezone.utc).isoformat(), "event": kind, **fields}
        with events_path.open("a") as stream:
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        print(json.dumps(row), flush=True)

    try:
        ledger.admit(file_hash(manifest_path))
        event("replacement_batch_admitted", additional_token_cap=EXTRA_CAP, historical_tokens=HISTORICAL_TOKENS)
        for cell in manifest["runs"]:
            check_freeze(manifest)
            frozen = manifest["tasks"][cell["task"]]
            task = load_frozen_task(cell, manifest)
            verify_funding(funding_path, required_tokens=EXTRA_CAP, model="glm-4.6v")
            directory = Path(manifest["run_root"]) / cell["run_id"]
            ledger.begin(str(directory))
            event("replacement_started", **cell)
            os.environ["OPENCOLLAB_API_KEY"] = credential
            try:
                await execute_scoped(
                    task,
                    directory,
                    funding_path,
                    ledger,
                    metadata={
                        **cell,
                        "frozen_version": manifest["frozen_version"],
                        "benchmark_manifest_sha256": manifest["original_manifest_sha256"],
                        "replacement_manifest_sha256": file_hash(manifest_path),
                        "expected_split_sha256": frozen["split_sha256"],
                        "benchmark_input_csv": task.csv,
                        "global_study_authorization": 6200000,
                        "replacement_subcap": EXTRA_CAP,
                        "host_harness_sha256": file_hash(Path(__file__)),
                    },
                )
            except Exception as exc:
                event("execution_returned_error", run_id=cell["run_id"], error=safe_cli_error(exc))
            finally:
                os.environ.pop("OPENCOLLAB_API_KEY", None)
            unknown = retain_connection_unknowns(ledger, str(directory), file_hash(manifest_path))
            summary_path = directory / "summary.json"
            if not summary_path.exists():
                raise BudgetStop("attempted_unit_without_summary; retain evidence and never auto-rerun")
            repository = Repository(directory, create=False)
            repository.verify_all()
            report = json.loads(summary_path.read_text())
            split = json.loads((directory / "private-data/protocol.json").read_text())["id"]
            if split != frozen["split_sha256"]:
                raise BudgetStop("replacement_split_integrity_failure")
            if report["application_success"]:
                external_delivery(directory, cell["task"], task.csv)
            ledger.finish(str(directory), report["application_success"])
            event(
                "replacement_finished",
                run_id=cell["run_id"],
                success=report["application_success"],
                stop_reason=report["stop_reason"],
                unknown_calls_retained=unknown,
                charged_or_reserved_tokens=ledger.snapshot(str(directory))["charged_or_reserved_tokens"],
            )
        state = json.loads(Path(ledger_path).read_text())
        before = json.loads((manifest_path.parent / "ledger-before.json").read_text())
        assert state["calls"][:530] == before["calls"] and state["pairs"] == before["pairs"]
        write_json(manifest_path.parent / "ledger-after.json", state)
        event(
            "replacement_batch_finished",
            new_model_requests_stopped=True,
            cumulative_tokens=sum(c["charged_tokens"] for c in state["calls"]),
        )
    finally:
        os.environ.pop("OPENCOLLAB_API_KEY", None)
        credential = ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run"])
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--ledger", required=True)
    parser.add_argument("--funding", required=True)
    parser.add_argument("--output")
    parser.add_argument("--suffix", default="-infra-replacement")
    parser.add_argument("--batch-id", default="edma5-infra-replacement-20261203")
    parser.add_argument("--authorized", action="store_true", help="Requires explicit authorization for this batch")
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(
            args.manifest,
            args.ledger,
            args.funding,
            args.output,
            suffix=args.suffix,
            batch_id=args.batch_id,
            authorized=args.authorized,
        )
        print(json.dumps({"prepared": True, "new_runs": 3, "model_requests": 0}))
    else:
        with Path(args.manifest).with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            asyncio.run(run(args.manifest, args.ledger, args.funding))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"success": False, "error": safe_cli_error(error)}), flush=True)
        raise SystemExit(2) from None
