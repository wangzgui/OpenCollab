"""Fresh-session, group-blinded semantic review after the frozen study has ended."""

import argparse
import asyncio
import dataclasses
import json
import os
import tempfile
from pathlib import Path

from auditor_ablation_continue import acknowledge, connection_check
from edma.ablation_ledger import AblationLedger
from edma.agents import SCIENTIFIC_REVIEW
from edma.contracts import canonical, file_hash
from edma.provider import ProviderSettings, create_transport, verify_funding

SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["verdict", "findings", "limitations"],
    "properties": {
        "verdict": {"enum": ["PASS", "FLAG", "INSUFFICIENT_EVIDENCE"]},
        "findings": {"type": "array", "items": {
            "type": "object", "required": ["claim", "evidence", "remedy"],
            "properties": {"claim": {"type": "string"}, "remedy": {"type": "string"},
                           "evidence": {"type": "array", "items": {
                               "enum": ["task_constraints", "checks", "hypotheses", "holdout"]}}}}},
        "limitations": {"type": "string"},
    },
}


class Submission:
    name = "submit_review"
    description = "Submit a limited evidence-linked post-hoc assessment, then stop."
    parameters = SCHEMA
    default_timeout = 10
    disable_outer_timeout = False

    def __init__(self):
        self.payload = None
        self.terminal_capture_accepted = False

    def to_openai_schema(self):
        return {"type": "function", "function": {
            "name": self.name, "description": self.description, "parameters": self.parameters}}

    async def execute_with_runtime(self, params, runtime):
        from opencollab.application.schema_validate import validate

        errors = validate(params, SCHEMA)
        if errors:
            return "Validation failed: " + "; ".join(errors)
        self.payload = params
        self.terminal_capture_accepted = True
        if getattr(runtime, "observations", None):
            runtime.observations.record_submission("Post-hoc review saved; no feedback to the original study")
        return "Review recorded."


def compact(packet):
    history = []
    for row in packet.get("hypotheses", []):
        card = row.get("card") or {}
        history.append({
            **{k: row.get(k) for k in ("id", "status", "value", "observed_validation_value")},
            "specification": {k: card.get(k) for k in (
                "model", "features", "parameters", "preprocessing", "transforms", "parents")},
            "hypothesis": card.get("hypothesis", "")[:800],
            "rationale": card.get("rationale", "")[:400],
            "text_truncated": len(card.get("hypothesis", "")) > 800 or len(card.get("rationale", "")) > 400,
        })
    return {"task_constraints": packet.get("task_constraints"), "checks": packet["checks"],
            "hypotheses": history, "holdout": packet.get("holdout"),
            "selected_experiment": packet.get("selected_experiment"), "interpretation": packet.get("interpretation"),
            "validation_warnings": packet.get("validation_warnings", []),
            "scope": "Full artifact hashes, code policy, predictions and metrics were checked deterministically. "
                     "This is a semantic assessment of summaries, not arbitrary full-code verification. "
                     "Truncated or absent evidence cannot justify confident extra claims."}


async def review(root, analysis, historical, funding, approval=None):
    from opencollab import OpenCollab, workflow

    ledger = AblationLedger(root / "ledger.json", historical)
    resource = verify_funding(funding, required_tokens=3150000, model="glm-4.6v")
    secret = os.environ.pop("OPENCOLLAB_API_KEY", "")
    if not secret:
        raise ValueError("protected local model credential is absent")
    protocol = json.loads((root / "protocol-frozen.json").read_text())
    if not all((root / "runs" / c["run_id"] / "study-outcome.json").exists() for c in protocol["runs"]):
        raise ValueError("post-hoc review requires all scheduled runs to have ended")
    destination = analysis / "semantic-review"
    destination.mkdir(exist_ok=False)
    policy = json.loads(approval.read_text()) if approval else None
    if policy and (not policy.get("user_approved") or policy.get("study") != "auditor-ablation"):
        raise ValueError("invalid study continuation approval")
    settings = ProviderSettings(model="glm-4.6v", max_output_tokens=768)
    (destination / "review-manifest.json").write_text(json.dumps({
        "review_code_sha256": file_hash(Path(__file__)), "provider": settings.public(),
        "per_case_tokens": 3333, "review_phase_cap": 100000, "schema": SCHEMA,
        "case_files": {p.name: file_hash(p) for p in sorted((analysis / "blinded-packets").glob("C*.json"))},
        "ground_truth": False, "original_runs_ended": True,
    }, indent=2) + "\n")
    # The private correspondence map is deliberately not read by the reviewer.
    for path in sorted((analysis / "blinded-packets").glob("C*.json")):
        packet = compact(json.loads(path.read_text()))
        tool = Submission()
        case_output = destination / path.stem
        case_output.mkdir()
        with tempfile.TemporaryDirectory(prefix="blinded-review-client-") as scratch:
            os.environ["OPENCOLLAB_API_KEY"] = secret
            model = create_transport(settings, scratch, ledger, "review", str(case_output), 3333, 0.1)
            model.authorized_until = resource["valid_until"]
            model.set_stage("posthoc-review")
            client = OpenCollab(scratch, model=settings.model, provider="openai",
                               api_key="transport-owned", config=settings.native_config())

            @workflow(name="blinded-posthoc-review")
            async def assessment(ctx, inputs):
                return await ctx.agent_run(canonical(inputs), label="posthoc-review",
                    system_prompt=SCIENTIFIC_REVIEW + " This is a blinded post-hoc review. "
                    "Use submit_review once. Do not guess group identity or treat deterministic validity "
                    "as proof of scientific claims. A proposed hypothesis is not an observed improvement claim. "
                    "Do not equate pipeline acceptance status with independent scientific correctness. "
                    "Findings are provisional, not adjudicated ground truth.",
                    tools=[tool], budget=3333, max_steps=2, timeout=90, cleanup_timeout=30)

            error_type = None
            agent_result = None
            workflow_reason = None
            try:
                result = await client.workflow(assessment, packet, llm=model, budget=3333,
                    artifacts=case_output / "trace", trace=True, max_steps=2, timeout=120, limit_mode="explicit")
                status = result.status
                workflow_reason = result.reason
                agent_result = dataclasses.asdict(result.output) if dataclasses.is_dataclass(result.output) else (
                    result.output if isinstance(result.output, dict) else None)
            except Exception as error:
                status, error_type = "failed", type(error).__name__
            finally:
                await model.close()
            (case_output / "assessment.json").write_text(json.dumps({
                "case": path.stem, "status": status, "error_type": error_type,
                "workflow_reason": workflow_reason, "agent_result": agent_result,
                "submission_accepted": bool(tool.payload is not None and tool.terminal_capture_accepted),
                "assessment": tool.payload, "adjudicated_ground_truth": False,
                "usage": ledger.snapshot(str(case_output)),
            }, indent=2) + "\n")
            model.boundary.scan(case_output)
            print(path.stem, status, flush=True)
            if any(c["status"] in {"pending", "unreconciled"} for c in ledger.snapshot()["calls"]):
                if not policy:
                    raise ValueError("unknown post-hoc usage retained; review paused")
                acknowledge(ledger, policy, connection_check())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--analysis", type=Path, required=True)
    parser.add_argument("--historical-ledger", type=Path, required=True)
    parser.add_argument("--funding", type=Path, required=True)
    parser.add_argument("--approval", type=Path)
    args = parser.parse_args()
    asyncio.run(review(args.root, args.analysis, args.historical_ledger, args.funding, args.approval))
