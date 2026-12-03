"""Real SDK, deterministic in-process Provider; no API, EDMA, data or Docker.

Run with the investigated OpenCollab import on PYTHONPATH. Every Usage value is
explicitly simulated; these results never enter the paid EDMA study ledger.
"""

from __future__ import annotations

import argparse
import asyncio
import dataclasses
import importlib.metadata
import inspect
import json
import os
import platform
from pathlib import Path
from typing import Any

import httpx
import openai

from opencollab import OpenCollab, RunControl
from opencollab.adapters.llm.types import LLMResponse, Usage

SCHEMA = {
    "type": "object",
    "properties": {"answer": {"type": "string"}},
    "required": ["answer"],
    "additionalProperties": False,
}
CASES = (
    "valid_capture",
    "prose_without_capture",
    "correction_capture",
    "invalid_then_valid",
    "invalid_both_passes",
    "timeout",
    "context_overflow",
    "provider_error",
    "budget_stop",
    "invalid_schema_definition",
    "broken_tool_metadata",
    "caller_cancellation",
)
AGENT_RUN_CASES = (
    "agent_run_prose",
    "agent_run_budget",
    "agent_run_timeout",
    "agent_run_custom_capture",
    "agent_run_reserved_capture",
)


class OfflineProvider:
    """Supply model responses to the actual Session execution machinery."""

    def __init__(self, case: str):
        self.case = case
        self.calls: list[dict[str, Any]] = []
        self.entered = asyncio.Event()

    @staticmethod
    def context_window():
        return 8192

    @staticmethod
    def estimate_request_tokens(messages, tools=None, **kwargs):
        # Stable simulated estimate, intentionally unrelated to GLM tokenization.
        return 100

    @staticmethod
    def is_context_error(exc):
        return isinstance(exc, openai.BadRequestError) and "context_length_exceeded" in str(exc)

    async def complete(self, messages, tools=None, **kwargs):
        index = len(self.calls)
        self.calls.append(
            {
                "call": index + 1,
                "tools": [t["function"]["name"] for t in tools or []],
                "tool_choice": kwargs.get("tool_choice"),
                "max_output_tokens": kwargs.get("max_output_tokens"),
                "message_count": len(messages),
            }
        )
        self.entered.set()
        if self.case in {"timeout", "caller_cancellation", "agent_run_timeout"}:
            await asyncio.Event().wait()
        if self.case == "provider_error":
            raise RuntimeError("offline injected transport failure")
        if self.case == "context_overflow":
            raise openai.BadRequestError(
                "context_length_exceeded: maximum context length exceeded",
                response=httpx.Response(400, request=httpx.Request("POST", "https://offline.invalid/v1")),
                body={"error": {"code": "context_length_exceeded"}},
            )
        valid = (
            self.case == "valid_capture"
            or self.case == "agent_run_custom_capture"
            and index == 0
            or self.case in {"correction_capture", "invalid_then_valid"}
            and index > 0
        )
        invalid = (
            self.case == "invalid_then_valid" and index == 0 or self.case == "invalid_both_passes" and index % 2 == 0
        )
        usage = Usage(10, 3)
        if valid or invalid:
            return LLMResponse(
                tool_calls=[
                    {
                        "id": f"offline-call-{index}",
                        "type": "function",
                        "function": {
                            "name": "submit_answer" if self.case == "agent_run_custom_capture" else "structured_output",
                            "arguments": json.dumps({"answer": "yes" if valid else 17}),
                        },
                    }
                ],
                usage=usage,
                finish_reason="tool_calls",
                provider_model="offline-scripted",
            )
        return LLMResponse(
            content="Ordinary text; no structured submission.",
            usage=usage,
            finish_reason="stop",
            provider_model="offline-scripted",
        )

    async def close(self):
        pass


class BrokenMetadataTool:
    """A faulty plugin object, not a stub of a framework method."""

    def __init__(self):
        self.reads = 0

    @property
    def name(self):
        self.reads += 1
        if self.reads > 1:
            raise ValueError("offline tool metadata access failure")
        return "broken_plugin"


class CustomCaptureTool:
    """Existing public Tool protocol workaround; no native correction policy."""

    name = "submit_answer"
    description = "Submit an answer conforming to the required schema."
    parameters = SCHEMA
    default_timeout = None
    disable_outer_timeout = False

    def __init__(self):
        self.captured = None

    def to_openai_schema(self):
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": self.parameters},
        }

    async def execute_with_runtime(self, params, runtime):
        self.captured = dict(params)
        return "Captured. Finish in text."


def observations(ctx):
    sessions = []
    for s in ctx.sessions:
        state = s.state
        phase = getattr(state.phase, "value", state.phase)
        sessions.append(
            {
                "aid": state.aid,
                "phase": phase,
                "terminal_reason": state.terminal_reason,
                "simulated_tokens": s.used_tokens,
                "steps": s.step_count,
                "pending_cleanup_tasks": len(s.pending_cleanup_tasks),
            }
        )
    return {
        "sessions": sessions,
        "agent_failures": list(ctx.agent_failures),
        "pending_cleanup_tasks": len(ctx.pending_cleanup_tasks),
        "simulated_workflow_tokens": ctx.tokens_spent(),
        "remaining_budget": ctx.tokens_remaining(),
    }


async def run_case(case: str, root: Path):
    workspace = root / case / "workspace"
    workspace.mkdir(parents=True)
    provider = OfflineProvider(case)
    recorded: dict[str, Any] = {"case": case}

    async def flow(ctx, _args):
        options: dict[str, Any] = {
            "label": "reused-role",
            "tools": [],
            "budget": 3000,
            "timeout": 0.1 if case == "timeout" else 3.0,
        }
        if case == "budget_stop":
            options["budget"] = 20
        if case == "broken_tool_metadata":
            options["tools"] = [BrokenMetadataTool()]
        schema = (
            {"type": "object", "properties": {"answer": {"type": "unsupported"}}}
            if (case == "invalid_schema_definition")
            else SCHEMA
        )
        try:
            if case in AGENT_RUN_CASES:
                observed = []
                capture = CustomCaptureTool()
                options["run_control"] = RunControl(
                    on_event=lambda e: observed.append(
                        {
                            "type": e.type,
                            "aid": e.aid,
                            "session_id": e.session_id,
                            "used_tokens": e.used_tokens,
                            "data": dict(e.data),
                        }
                    )
                )
                if case == "agent_run_budget":
                    options["budget"] = 20
                if case == "agent_run_timeout":
                    options["timeout"] = 0.1
                if case == "agent_run_custom_capture":
                    options["tools"] = [capture]
                if case == "agent_run_reserved_capture":
                    from opencollab.application.structured_output import StructuredOutputTool

                    options["tools"] = [StructuredOutputTool(SCHEMA)]
                outcome = await ctx.agent_run("Submit an answer.", **options)
                recorded["agent_run_result"] = dataclasses.asdict(outcome)
                recorded["custom_tool_payload"] = capture.captured
                recorded["run_control_events"] = observed
                recorded["return_value"] = outcome.output
            elif case == "caller_cancellation":
                task = asyncio.create_task(ctx.agent("Submit an answer.", schema=schema, **options))
                await provider.entered.wait()
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    recorded["caller_cancellation_propagated"] = True
            else:
                recorded["return_value"] = await ctx.agent("Submit an answer.", schema=schema, **options)
        except Exception as exc:
            recorded["raised"] = {"type": type(exc).__name__, "message": str(exc)}
        recorded["at_return"] = observations(ctx)
        await asyncio.wait_for(ctx.wait_for_pending_cleanup(), 3.0)
        recorded["after_public_cleanup_wait"] = observations(ctx)
        return recorded.get("return_value")

    client = OpenCollab(
        workspace,
        model="offline-scripted",
        api_key="offline-unused",
        base_url="https://offline.invalid/v1/",
        config={"max_output_tokens": 256},
    )
    result = await client.workflow(
        flow,
        llm=provider,
        budget=10000,
        concurrency=1,
        max_steps=4,
        artifacts=root / case / "trace",
        trace=True,
        timeout=8,
        cleanup_timeout=3,
        limit_mode="explicit",
    )
    recorded.update(
        workflow={k: getattr(result, k) for k in ("status", "reason", "tokens")},
        workflow_metrics=result.metrics,
        scripted_provider_calls=provider.calls,
        token_kind="simulated Usage(10, 3) per returned response; zero paid/API requests",
    )
    recorded["workflow"]["agent_failures"] = list(result.agent_failures)
    trace_file = root / case / "trace/orchestration.jsonl"
    if trace_file.exists():
        from collections import Counter

        recorded["trace_event_counts"] = dict(
            Counter(json.loads(line)["type"] for line in trace_file.read_text().splitlines())
        )
    snapshots = []
    for path in sorted((root / case / "trace").glob("[0-9]*.json")):
        snapshot = OpenCollab.read_session_snapshot(path)
        snapshots.append(
            {
                "file": path.name,
                "session_state": snapshot.get("session_state"),
                "message_count": len(snapshot.get("messages", [])),
            }
        )
    recorded["public_snapshot_inspection"] = snapshots
    (root / case / "result.json").write_text(json.dumps(recorded, indent=2, default=str) + "\n")
    return recorded


async def main(destination: Path, cases=CASES):
    # Remove any inherited live credential from this process only. Nothing is
    # changed in the user's protected configuration or OS/network settings.
    for name in ("OPENCOLLAB_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
        os.environ.pop(name, None)
    destination.mkdir(parents=True, exist_ok=False)
    rows = []
    for case in cases:
        row = await run_case(case, destination)
        rows.append(row)
        print(
            json.dumps(
                {
                    "case": case,
                    "return_value": row.get("return_value"),
                    "raised": row.get("raised"),
                    "workflow_status": row["workflow"]["status"],
                    "provider_calls": len(row["scripted_provider_calls"]),
                    "agent_failures": row["at_return"]["agent_failures"],
                }
            ),
            flush=True,
        )
    environment = {
        "python": platform.python_version(),
        "os": platform.platform(),
        "dependencies": {n: importlib.metadata.version(n) for n in ("opencollab", "openai", "httpx")},
        "schema_agent_signature": str(inspect.signature(type(OpenCollab).__call__)),
        "real_model_calls": 0,
        "paid_ledger_modified": False,
    }
    from opencollab.application.workflow import WorkflowContext

    environment["schema_agent_signature"] = str(inspect.signature(WorkflowContext.agent))
    environment["agent_run_signature"] = str(inspect.signature(WorkflowContext.agent_run))
    environment["agent_run_supports_schema"] = "schema" in inspect.signature(WorkflowContext.agent_run).parameters
    environment["schema_agent_supports_run_control"] = (
        "run_control" in inspect.signature(WorkflowContext.agent).parameters
    )
    environment["run_control_public"] = dataclasses.is_dataclass(RunControl)
    (destination / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    (destination / "results.json").write_text(json.dumps(rows, indent=2, default=str) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--cases", nargs="+", choices=CASES + AGENT_RUN_CASES, default=list(CASES + AGENT_RUN_CASES))
    args = parser.parse_args()
    asyncio.run(main(args.output.resolve(), args.cases))
