"""Production execution entry points. Importing this module never makes requests."""

import dataclasses
import importlib.metadata
import json
import tempfile
from pathlib import Path

from .budget import BudgetStop
from .contracts import Task, digest, file_hash
from .execution.runner import DockerRunner
from .provider import PRICING, ProviderFailure, ProviderSettings, create_transport, verify_funding
from .study_budget import StudyLedger
from .workflow import run_with_opencollab


def source_identity():
    directory = Path(__file__).parent
    return digest({p.relative_to(directory).as_posix(): file_hash(p) for p in sorted(directory.rglob("*.py"))})


def default_ledger():
    # Independent 1.2M V0.2 authorization includes all earlier calls and reservations.
    return StudyLedger(Path.home() / ".local/state/edma/glm45air-v02.json", caps={"smoke": 300000, "pilot": 900000})


def controller_versions():
    return {
        name: importlib.metadata.version(name)
        for name in ("opencollab", "openai", "httpx", "numpy", "pandas", "scikit-learn")
    }


async def run_live(task, output, funding_file, phase, *, ledger=None, settings=None, freeze=None):
    ledger = ledger or default_ledger()
    funding = verify_funding(funding_file, required_tokens=ledger.total_cap)
    settings = settings or ProviderSettings()
    smoke_ceiling = 100000 if ledger.total_cap in {600000, 1200000} else 30000
    if phase == "smoke" and task.limits.total_tokens > smoke_ceiling:
        raise ValueError("smoke task exceeds its authorized per-run ceiling")
    if phase == "pilot" and task.limits.total_tokens > ledger.caps["pilot"] // 2:
        raise ValueError("pilot run token budget must be <= half the authorized pilot budget")
    import os

    if not os.environ.get("OPENCOLLAB_API_KEY"):
        raise ProviderFailure("OPENCOLLAB_API_KEY is absent; configure a newly rotated key locally")
    runner = DockerRunner(task.image, task.limits)
    image_id = runner.preflight()
    task = dataclasses.replace(task, image=image_id)
    if Path(output).exists():
        raise ValueError("run output already exists")
    identity = source_identity()
    metadata = {
        "provider": settings.public(),
        "funding": funding,
        "phase": phase,
        "source_sha256": identity,
        "image_id": image_id,
        "data_sha256": file_hash(Path(task.csv)),
        "organization": task.mode,
        "controller_versions": controller_versions(),
    }
    if phase == "pilot":
        if not freeze:
            raise ValueError("pilot runs require a frozen pilot manifest")
        frozen = json.loads(Path(freeze).read_text(encoding="utf-8"))
        normalized = dataclasses.asdict(task)
        normalized.pop("mode")
        if frozen["contract"] != {
            "task": normalized,
            "provider": settings.public(),
            "source_sha256": identity,
            "controller_versions": controller_versions(),
        }:
            raise ValueError("pilot task, image, model settings or source changed after freeze")
        for field, path in (
            ("data_sha256", task.csv),
            ("test_sha256", task.test_csv),
            ("submission_sha256", task.sample_submission),
        ):
            if frozen[field] != file_hash(Path(path)):
                raise ValueError("pilot input changed after freeze")
        metadata["pilot_manifest_sha256"] = file_hash(Path(freeze))
    run_id = str(Path(output).resolve())
    with tempfile.TemporaryDirectory(prefix="edma-provider-") as scratch:
        transport = create_transport(
            settings, scratch, ledger, phase, run_id, task.limits.total_tokens, task.limits.max_cost
        )
        transport.max_calls = task.limits.max_steps * task.limits.max_experiments
        transport.authorized_until = funding["valid_until"]
        metadata["effective_configuration"] = transport.effective_configuration
        metadata["organization_limits"] = {
            "shared_max_model_calls": transport.max_calls,
            "single_session_max_steps": task.limits.max_steps * task.limits.max_experiments,
            "multi_session_max_steps": task.limits.max_steps,
            "multi_stage_token_budget": task.limits.stage_tokens,
            "single_session_token_budget": task.limits.total_tokens,
            "note": (
                "Shared call/token limits; session reset, history length and stage caps "
                "remain organizational differences"
            ),
        }
        try:
            if phase == "pilot":
                with ledger.locked() as state:
                    groups = state.setdefault("pilot_groups", {})
                    group_key = (
                        metadata["pilot_manifest_sha256"] + ":" + task.mode
                        if ledger.total_cap in {600000, 1200000}
                        else task.mode
                    )
                    if group_key in groups:
                        raise BudgetStop("pilot_group_already_authorized; no automatic repeated run")
                    groups[group_key] = run_id
            result, report = await run_with_opencollab(
                task,
                output,
                llm=transport,
                pricing=PRICING,
                runner=runner,
                model_settings=settings,
                run_metadata=metadata,
            )
            return {
                "framework_status": result.status,
                "application_success": report["application_success"],
                "output": str(output),
                "usage": ledger.snapshot(run_id),
            }
        finally:
            await transport.close()
            if Path(output).is_dir():
                from .memory import Repository

                repo = Repository(Path(output), create=False)
                repo.publish("provider-usage-final.json", ledger.snapshot(run_id))
                transport.boundary.scan(output)


def freeze_pilot(task: Task, destination: Path, settings=None):
    from .data import prepare

    settings = settings or ProviderSettings()
    if not task.test_csv or not task.sample_submission:
        raise ValueError("this pilot requires test_csv and sample_submission")
    if destination.exists():
        raise ValueError("pilot manifest already exists")
    image = DockerRunner(task.image, task.limits).preflight()
    task = dataclasses.replace(task, image=image)
    normalized = dataclasses.asdict(task)
    normalized.pop("mode")
    with tempfile.TemporaryDirectory(prefix="edma-freeze-") as scratch:
        prepared = prepare(task, Path(scratch))
        split_id = prepared["protocol"]["id"]
    record = {
        "contract": {
            "task": normalized,
            "provider": settings.public(),
            "source_sha256": source_identity(),
            "controller_versions": controller_versions(),
        },
        "data_sha256": file_hash(Path(task.csv)),
        "test_sha256": file_hash(Path(task.test_csv)),
        "submission_sha256": file_hash(Path(task.sample_submission)),
        "split_id": split_id,
        "study": "one independent single run and one independent multi run; exploratory only",
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
    return record


def safe_cli_error(exc):
    if isinstance(exc, (ProviderFailure, BudgetStop)):
        return str(exc)
    return f"{type(exc).__name__}: operation failed; inspect sanitized run evidence"
