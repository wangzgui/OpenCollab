import pytest
from edma.application import Controller
from edma.budget import Pricing
from edma.memory import Repository
from support import SOURCE, FixtureRunner, make_card


@pytest.mark.asyncio
async def test_controller_history_repair_and_selection(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(fail_first=True), Pricing(0, 0, "TEST ONLY"))
    c.initialize()
    assert "train_validation_shift" in c.planning_context()["data_profile"]
    c.accept_plan(make_card(0))
    await c.execute(SOURCE)

    def audit():
        refs = sorted(c.current_evidence)
        for suffix in ("execution.json", "runner.json"):
            c.read_evidence(next(r for r in reversed(refs) if r.endswith(suffix)))
        return {"verdict": "PASS", "findings": [{"claim": "checked", "evidence": refs}], "next_action": "continue"}

    assert c.audit(audit()) == "repair"
    await c.execute(SOURCE)
    assert c.audit(audit()) == "next"
    assert c.history[0]["status"] == "accepted"
    assert len(c.history[0]["attempts"]) == 2
    with pytest.raises(ValueError, match="duplicate"):
        c.accept_plan(make_card(0))
    c.accept_plan(make_card(1))
    await c.execute(SOURCE)
    assert c.audit(audit()) == "next"
    await c.final_evaluation()
    result = c.finish("test_completed")
    assert len(result["experiments"]) == 2
    assert result["final"]["holdout"]["passed"]
    assert len(c.runner.calls) == 4
    assert c.repo.verify_all() > 15
    assert (c.repo.root / "report.md").is_file()


@pytest.mark.asyncio
async def test_auditor_scope_and_unsubmitted_candidate(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "TEST ONLY"))
    c.initialize()
    c.accept_plan(make_card(0))
    with pytest.raises(ValueError):
        c.audit_context()
    await c.execute(SOURCE)
    with pytest.raises(ValueError):
        c.read_evidence("../private-data/protocol.json")
    payload = {
        "verdict": "PASS",
        "findings": [{"claim": "unfounded", "evidence": ["nonexistent"]}],
        "next_action": "repair",
    }
    assert c.audit(payload) == "evidence_repair"
    assert c.attempt == 0 and len(c.runner.calls) == 1
    assert c.audit(payload) == "next"
    assert len(c.runner.calls) == 1 and c.history[-1]["status"] == "failed"
