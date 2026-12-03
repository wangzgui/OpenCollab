"""Read original evidence through the public snapshot reader; never write runs."""

import argparse
import json
from pathlib import Path

from opencollab import OpenCollab

TARGETS = {"T3-r2-multi": "e001", "T2-r2-multi": "e001", "T5-r3-multi": "e001", "T5-r2-multi": "e002"}


def inspect_case(root, experiment):
    history = [json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()]
    trace = [json.loads(line) for line in (root / "opencollab/orchestration.jsonl").read_text().splitlines()]
    start = next(
        e["time"]
        for e in history
        if e["type"] == "experiment_executed" and e["experiment"] == experiment and e["attempt"] == 0
    )
    end = next(
        e["time"]
        for e in history
        if e["type"] == "audit_completed" and e["experiment"] == experiment and e["attempt"] == 0
    )
    relevant = [e for e in trace if start <= e["timestamp"] <= end]
    starts = [e for e in relevant if e["type"] == "workflow_agent_started"]
    ids = {e["payload"]["aid"] for e in starts if e["payload"]["label"] == "auditor"}
    sessions = []
    for path in sorted((root / "opencollab").glob("[0-9]*_auditor.json")):
        d = OpenCollab.read_session_snapshot(path)
        if d["aid"] not in ids:
            continue
        state = d["session_state"]
        messages = d["messages"]
        sessions.append(
            {
                "file": path.name,
                "aid": d["aid"],
                "phase": state.get("phase"),
                "terminal_reason": state.get("terminal_reason"),
                "used_tokens": state.get("used_tokens"),
                "step_count": state.get("step_count"),
                "state_keys": sorted(state),
                "message_count": len(messages),
                "last_assistant_text": next(
                    (m.get("content") for m in reversed(messages) if m.get("role") == "assistant"), None
                ),
                "last_tool_results": [m.get("content") for m in messages if m.get("role") == "tool"][-3:],
            }
        )
    logs = [e for e in relevant if e["type"] == "workflow_log"]
    errors = [e for e in relevant if e["type"] in {"tool_error", "error", "session_terminal", "budget_decision"}]
    calls = [e for e in relevant if e["type"] == "llm_call" and e.get("aid") in ids]
    compact_calls = []
    for e in calls:
        p = e["payload"]
        compact_calls.append(
            {
                "trace_step": e["step"],
                "aid": e["aid"],
                "finish_reason": p.get("finish_reason"),
                "usage": p.get("usage"),
                "session_step": p.get("session_step"),
                "content": p.get("content"),
                "tool_calls": p.get("tool_calls"),
                "request_tool_choice": p.get("request_tool_choice"),
            }
        )
    artifact = root / "artifacts" / f"{experiment}.a0.audit.json"
    captures = [e for e in relevant if e["type"] == "tool_exec" and e["payload"].get("tool") == "structured_output"]
    repair = next(
        (
            e
            for e in history
            if e["type"] == "recovery"
            and e.get("experiment") == experiment
            and e.get("action") == "code_repair"
            and e.get("attempt") == 0
        ),
        None,
    )
    duplicate_execution = next(
        (
            e
            for e in history
            if e["type"] == "experiment_executed" and e.get("experiment") == experiment and e.get("attempt") == 1
        ),
        None,
    )
    extra_executor_calls = []
    if repair and duplicate_execution:
        window = [e for e in trace if repair["time"] <= e["timestamp"] <= duplicate_execution["time"]]
        executor_ids = {
            e["payload"]["aid"]
            for e in window
            if e["type"] == "workflow_agent_started" and e["payload"]["label"] == "executor"
        }
        extra_executor_calls = [e for e in window if e["type"] == "llm_call" and e.get("aid") in executor_ids]
    attempts = {}
    for attempt in (0, 1):
        prefix = f"{experiment}.a{attempt}"
        runner = root / "artifacts" / f"{prefix}.runner.json"
        if runner.exists():
            r = json.loads(runner.read_text())
            validation = json.loads((root / "artifacts" / f"{prefix}.validation.json").read_text())
            execution = json.loads((root / "artifacts" / f"{prefix}.execution.json").read_text())
            attempts[str(attempt)] = {
                "input_hashes": r["input_hashes"],
                "validation_passed": validation["passed"],
                "value": validation["value"],
                "runner": r,
                "resources": execution.get("resources"),
            }
            jobs = []
            for job in sorted((root / "artifacts").glob(f"{prefix}*.runner.json")):
                data = json.loads(job.read_text())
                output = json.loads(job.with_name(job.name.replace(".runner.json", ".execution.json")).read_text())
                jobs.append(
                    {
                        "scope": job.name.removeprefix(prefix).removesuffix(".runner.json") or "base",
                        "artifact": job.name,
                        "input_hashes": data["input_hashes"],
                        "runner_seconds": data["seconds"],
                        "resources": output.get("resources", {}),
                    }
                )
            attempts[str(attempt)]["jobs"] = jobs
    duplicate = {}
    if "1" in attempts:
        left = {j["scope"]: j for j in attempts["0"]["jobs"]}
        right = {j["scope"]: j for j in attempts["1"]["jobs"]}
        duplicate = {
            "job_count": len(right),
            "matching_scopes": set(left) == set(right),
            "all_job_inputs_identical": set(left) == set(right)
            and all(left[k]["input_hashes"] == right[k]["input_hashes"] for k in left),
            "runner_seconds": sum(j["runner_seconds"] for j in right.values()),
            "pipeline_fit_seconds": sum(j["resources"]["pipeline_fit_seconds"] for j in right.values()),
            "cpu_seconds": sum(j["resources"]["cpu_seconds"] for j in right.values()),
        }
    return {
        "run_id": root.name,
        "experiment": experiment,
        "audit_window": [start, end],
        "audit_session_ids": sorted(ids),
        "sessions": sessions,
        "structured_correction_created": len(ids) > 1,
        "workflow_logs": logs,
        "errors_and_terminals": errors,
        "calls": compact_calls,
        "first_audit_artifact": json.loads(artifact.read_text()),
        "attempts": attempts,
        "successful_structured_tool_executions_in_window": len(captures),
        "historical_python_return_value_directly_logged": False,
        "return_value_basis": (
            "Infer from capture traces, terminal snapshots and pinned return branches; not direct instrumentation"
        ),
        "correction_provider_calls": sum(c["aid"] != min(ids) for c in compact_calls) if ids else 0,
        "extra_executor_calls": len(extra_executor_calls),
        "extra_executor_tokens": sum(
            e["payload"]["usage"]["input_tokens"] + e["payload"]["usage"]["output_tokens"] for e in extra_executor_calls
        ),
        "duplicate_attempt_cost": duplicate,
        "controller_events": [
            e
            for e in history
            if e.get("experiment") == experiment and e["type"] in {"audit_completed", "audit_disposition", "recovery"}
        ],
        "audit_window_reported_tokens": sum(
            c["usage"]["input_tokens"] + c["usage"]["output_tokens"] for c in compact_calls if c.get("usage")
        ),
    }


def main(runs, destination):
    destination.mkdir(parents=True, exist_ok=False)
    results = []
    for run, experiment in TARGETS.items():
        row = inspect_case(runs / run, experiment)
        (destination / f"{run}-{experiment}.json").write_text(json.dumps(row, indent=2) + "\n")
        results.append(row)
        print(
            json.dumps(
                {
                    "run": run,
                    "experiment": experiment,
                    "sessions": [{k: s[k] for k in ("file", "phase", "terminal_reason")} for s in row["sessions"]],
                    "logs": [e["payload"] for e in row["workflow_logs"]],
                    "errors": [e["payload"] for e in row["errors_and_terminals"] if e["type"] == "tool_error"],
                    "audit_verdict": row["first_audit_artifact"]["verdict"],
                    "next_action": row["first_audit_artifact"]["next_action"],
                    "calls": len(row["calls"]),
                    "tokens": row["audit_window_reported_tokens"],
                }
            )
        )
    (destination / "index.json").write_text(
        json.dumps(
            [
                {"run_id": r["run_id"], "experiment": r["experiment"], "file": f"{r['run_id']}-{r['experiment']}.json"}
                for r in results
            ],
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(args.runs, args.output)
