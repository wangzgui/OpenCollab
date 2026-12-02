"""Run the unchanged scientific Workflow with an explicit study transport."""

import dataclasses
import tempfile
from pathlib import Path

from ..contracts import file_hash
from ..execution.runner import DockerRunner
from ..live import controller_versions, source_identity
from ..memory import Repository
from ..provider import ProviderSettings, create_transport, verify_funding
from ..workflow import run_with_opencollab


async def execute(task, output, funding_path, ledger, *, phase, metadata=None):
    settings = ProviderSettings(model="glm-4.6v")
    funding = verify_funding(funding_path, required_tokens=ledger.total_cap, model=settings.model)
    output = Path(output).resolve()
    if output.exists():
        raise ValueError("immutable run output already exists")
    runner = DockerRunner(task.image, task.limits)
    task = dataclasses.replace(task, image=runner.preflight())
    configuration = {
        "study": "edma5",
        "provider": settings.public(),
        "funding": funding,
        "phase": phase,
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
        **(metadata or {}),
    }
    with tempfile.TemporaryDirectory(prefix="edma5-provider-") as workspace:
        transport = create_transport(
            settings,
            workspace,
            ledger,
            phase,
            str(output),
            task.limits.total_tokens,
            task.limits.max_cost,
        )
        transport.max_calls = task.limits.max_steps * task.limits.max_experiments
        transport.authorized_until = funding["valid_until"]
        configuration["effective_configuration"] = transport.effective_configuration
        try:
            result, report = await run_with_opencollab(
                task,
                output,
                llm=transport,
                pricing=settings.pricing,
                runner=runner,
                model_settings=settings,
                run_metadata=configuration,
            )
            return {
                "framework_status": result.status,
                "application_success": report["application_success"],
                "stop_reason": report["stop_reason"],
                "output": str(output),
                "charged_or_reserved_tokens": ledger.snapshot(str(output))["charged_or_reserved_tokens"],
            }
        finally:
            await transport.close()
            if (output / "registry.json").exists():
                repo = Repository(output, create=False)
                repo.publish("provider-usage-final.json", ledger.snapshot(str(output)))
                transport.boundary.scan(output)
