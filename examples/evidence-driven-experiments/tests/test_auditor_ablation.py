import json

import pytest
from edma.budget import BudgetStop, Pricing
from edma.role_budget import RoleBudget
from edma.workflow import run_with_opencollab
from support import FixtureRunner, ScriptedModel


def test_incremental_ledger_keeps_history_and_unknown_reservations(tmp_path):
    from edma.ablation_ledger import AblationLedger

    history = tmp_path / "history.json"
    history.write_text(json.dumps({"calls": [{"charged_tokens": 3028005}]}))
    original = history.read_bytes()
    ledger = AblationLedger(tmp_path / "study.json", history)
    identity = ledger.reserve("smoke", "smoke-full", 25000, 1000)
    ledger.settle(identity, None, error_type="APITimeoutError")
    assert ledger.snapshot()["charged_or_reserved_tokens"] == 1000
    with pytest.raises(BudgetStop, match="pending_or_unknown"):
        ledger.reserve("pilot", "T1-r1-full", 100000, 1000)
    assert history.read_bytes() == original


def test_review_authorization_is_separate_and_run_cap_is_fixed(tmp_path):
    from edma.ablation_ledger import AblationLedger

    history = tmp_path / "history.json"
    history.write_text(json.dumps({"calls": [{"charged_tokens": 3028005}]}))
    ledger = AblationLedger(tmp_path / "study.json", history)
    with pytest.raises(BudgetStop, match="invalid_study_scope"):
        ledger.reserve("pilot", "bad", 100001, 1000)
    identity = ledger.reserve("review", "review-001", 10000, 1000)
    ledger.settle(identity, {"input_tokens": 300, "output_tokens": 50})
    assert ledger.snapshot("review-001")["charged_or_reserved_tokens"] == 350


def test_audit_pool_is_not_lent_to_research():
    budget = RoleBudget(100000, 40000)
    budget.select("planner", 0)
    assert budget.allowance(32000, 0) == 32000
    budget.select("executor", 45000)
    assert budget.allowance(32000, 45000) == 15000
    budget.select("planner", 59900)
    with pytest.raises(BudgetStop, match="research_role_pool"):
        budget.allowance(32000, 59900)
    assert budget.snapshot()["unspent_audit_not_transferable"] == 40000


def test_auditor_cannot_spend_research_pool():
    budget = RoleBudget(100000, 40000)
    budget.select("auditor", 0)
    assert budget.allowance(32000, 0) == 32000
    with pytest.raises(BudgetStop, match="audit_role_pool"):
        budget.allowance(32000, 39900)
    assert budget.used["research"] == 0


@pytest.mark.parametrize("policy", ["required", "deterministic_ablation"])
@pytest.mark.parametrize("fail_first", [False, True])
@pytest.mark.asyncio
async def test_real_workflow_ablation_preserves_validator(task, tmp_path, policy, fail_first):
    class ObservedModel(ScriptedModel):
        def __init__(self):
            super().__init__()
            self.stages = []

        def set_stage(self, stage):
            self.stages.append(stage)

    task.mode = "multi"
    task.audit_policy = policy
    task.limits.total_tokens = 100000
    task.limits.stage_tokens = 32000
    runner = FixtureRunner(fail_first=fail_first)
    model = ObservedModel()
    output = tmp_path / "run"
    _, report = await run_with_opencollab(
        task, output, llm=model, pricing=Pricing(0, 0, "offline fixture"),
        runner=runner, audit_token_pool=40000,
    )
    assert report["application_success"]
    assert len(report["experiments"]) == 3
    validations = [json.loads(p.read_text()) for p in (output / "artifacts").glob("e*.a*.validation.json")]
    assert validations and any(v["passed"] for v in validations)
    if fail_first:
        assert any(not v["passed"] for v in validations)
    if policy == "deterministic_ablation":
        assert "auditor" not in model.stages and model.audit_count == 0
        for artifact in (output / "artifacts").glob("e*.a*.audit.json"):
            audit = json.loads(artifact.read_text())
            assert audit["origin"] in {"controller_ablation", "controller_deterministic"}
    else:
        assert "auditor" in model.stages and model.audit_count > 0
    role = json.loads((output / "artifacts/role-budget.json").read_text())
    assert role["caps"] == {"research": 60000, "audit": 40000}
    if policy == "deterministic_ablation":
        assert role["used"]["audit"] == 0 and role["unspent_audit_not_transferable"] == 40000
