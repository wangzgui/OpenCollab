import importlib.util
import json
import sys

import pytest
from edma.budget import Pricing
from edma.workflow import run_with_opencollab
from support import FixtureRunner, ScriptedModel

pytestmark = pytest.mark.skipif(
    sys.platform == "win32" or importlib.util.find_spec("opencollab") is None,
    reason="Real OpenCollab needs the pinned Linux installation",
)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["single", "multi"])
async def test_real_framework_multiple_experiments(task, tmp_path, mode):
    task.mode = mode
    task.limits.wall_seconds = 600
    model = ScriptedModel(mode)
    runner = FixtureRunner()
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=model, pricing=Pricing(0, 0, "TEST ONLY scripted tokens"), runner=runner
    )
    assert result.ok, (result.reason, report)
    assert len(report["experiments"]) == 3, report
    assert all(row["status"] == "accepted" for row in report["experiments"]), report
    assert report["budget"]["tokens"] == result.tokens > 0
    assert len(runner.calls) == 4
    if mode == "single":
        assert any("Live Controller state:" in str(messages) for messages in model.calls)
    manifests = list((tmp_path / "run" / "opencollab").rglob("workflow.json"))
    assert manifests
    record = json.loads(manifests[0].read_text())
    assert record["tokens_spent"] == result.tokens
    assert record["sessions"] == (1 if mode == "single" else 9)
    traces = list((tmp_path / "run" / "opencollab").rglob("*.jsonl"))
    assert traces
    assert "workflow_agent_started" in "\n".join(path.read_text() for path in traces)


@pytest.mark.asyncio
async def test_real_framework_repair_and_context_independence(task, tmp_path):
    task.limits.max_experiments = 1
    model = ScriptedModel(audit_reject_first=True)
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=model, pricing=Pricing(0, 0, "TEST ONLY"), runner=FixtureRunner()
    )
    assert result.ok
    assert len(report["experiments"][0]["attempts"]) == 2, report
    assert report["experiments"][0]["status"] == "accepted"
    auditor_calls = [messages for messages in model.calls if "independent Auditor" in str(messages)]
    assert auditor_calls
    assert all("You are the Executor" not in str(messages) for messages in auditor_calls)


@pytest.mark.asyncio
async def test_invalid_plan_stops_with_failure_evidence(task, tmp_path):
    model = ScriptedModel(no_plan=True)
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=model, pricing=Pricing(0, 0, "TEST ONLY"), runner=FixtureRunner()
    )
    assert result.ok
    assert report["stop_reason"] == "planning_failure_limit"
    assert not report["experiments"]
    assert report["analysis"]["best"] is None


@pytest.mark.asyncio
async def test_rejected_plan_feedback_and_parameter_contract_reach_next_planner(task, tmp_path):
    class InvalidThenValid(ScriptedModel):
        rejected = False

        async def complete(self, messages, tools=None, **kwargs):
            reply = await super().complete(messages, tools, **kwargs)
            if "You are the Planner" in str(messages) and not self.rejected:
                payload = json.loads(reply.tool_calls[0]["function"]["arguments"])
                payload["parameters"] = {"random_state": 42, "max_iter": 1000}
                reply.tool_calls[0]["function"]["arguments"] = json.dumps(payload)
                self.plan_count = 0
                self.rejected = True
            return reply

    task.limits.max_experiments = 1
    model = InvalidThenValid()
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=model, pricing=Pricing(0, 0, "TEST ONLY"), runner=FixtureRunner()
    )
    assert result.ok and report["application_success"], report
    calls = [m for m in model.calls if "You are the Planner" in str(m)]
    assert len(calls) == 2
    assert "model_parameter_contract" in str(calls[0]) and "controller_fixed_parameters" in str(calls[0])
    assert any(m.get("role") == "tool" and "random_state" in str(m.get("content")) for m in calls[1])
    assert not (tmp_path / "run/artifacts/plan-rejection-001.json").exists()


@pytest.mark.asyncio
async def test_deterministic_failure_routes_one_repair_without_llm_audit(task, tmp_path):
    task.limits.max_experiments = 1
    model = ScriptedModel()
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=model, pricing=Pricing(0, 0, "TEST ONLY"), runner=FixtureRunner(fail_first=True)
    )
    assert result.ok and report["application_success"], report
    attempts = report["experiments"][0]["attempts"]
    assert len(attempts) == 2 and model.audit_count == 1
    directory = tmp_path / "run/artifacts"
    rejected = json.loads((directory / attempts[0]["audit"]).read_text())
    accepted = json.loads((directory / attempts[1]["audit"]).read_text())
    assert rejected["verdict"] == "REJECT" and rejected["origin"] == "controller_deterministic"
    assert accepted["verdict"] == "PASS" and accepted["origin"] == "llm"
    assert len([messages for messages in model.calls if "independent Auditor" in str(messages)]) == 3
