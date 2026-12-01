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
