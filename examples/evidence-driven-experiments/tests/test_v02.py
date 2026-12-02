import json
import os
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from edma.agents import ControllerTool
from edma.application import Controller
from edma.benchmark import evaluate
from edma.budget import BudgetStop, Pricing
from edma.data import prepare
from edma.execution.code_policy import inspect_code
from edma.execution.runner import DockerRunner
from edma.memory import Repository
from support import FixtureRunner, make_card

ROOT = Path(__file__).resolve().parents[1]


def test_recorded_pilot_contract_errors():
    artifacts = ROOT / "verification/live-v01/pilot-single/artifacts"
    assert any("filename" in e for e in inspect_code((artifacts / "e001.a0.code.py.txt").read_text()))
    assert any("dict" in e for e in inspect_code((artifacts / "e001.a1.code.py.txt").read_text()))


@pytest.mark.parametrize("protocol", ["time", "group", "kfold", "stratified_kfold"])
def test_split_isolation(task, tmp_path, protocol):
    frame = pd.read_csv(task.csv)
    frame["visit"] = pd.date_range("2020-01-01", periods=30).repeat(4)
    frame.to_csv(task.csv, index=False)
    task.split = protocol
    task.split_column = "visit" if protocol in {"time", "group"} else None
    prepared = prepare(task, tmp_path / "profile")
    train, valid, holdout = (prepared["ids"][k] for k in ("train", "validation", "holdout"))
    if task.split_column:
        assert "visit" not in prepared["features"]
        keys = [set(frame.visit.iloc[ids]) for ids in (train, valid, holdout)]
        assert not keys[0] & keys[1] and not keys[0] & keys[2] and not keys[1] & keys[2]
        if protocol == "time":
            assert max(keys[0]) < min(keys[1]) <= max(keys[1]) < min(keys[2])
    else:
        validation = []
        for fold in prepared["protocol"]["folds"]:
            assert not set(fold["train"]) & set(fold["validation"])
            validation.extend(fold["validation"])
        assert len(validation) == len(set(validation)) == len(frame) - len(holdout)
        assert not set(validation) & set(holdout)


@pytest.mark.asyncio
async def test_evidence_only_repair_then_compute_after_token_exhaustion(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "fixture"))
    c.initialize()
    c.accept_plan(make_card(0))
    tool = ControllerTool(c, "run_candidate")
    result = json.loads(
        await tool.execute_with_runtime({"experiment_id": "e001", "attempt": 0}, SimpleNamespace(observations=None))
    )
    assert result["passed"]
    audit = {
        "verdict": "PASS",
        "findings": [{"claim": "execution observed", "evidence": ["e001.a0.code.py"]}],
        "next_action": "retain",
    }
    assert c.audit(audit) == "evidence_repair"
    with pytest.raises(ValueError):
        await c.execute("replacement")
    for identity in result["current_metadata_reads"]:
        c.read_evidence(identity)
    audit["findings"][0]["evidence"] = result["required_pass_citations"]
    assert c.audit(audit) == "next" and len(c.runner.calls) == 1
    c.budget.tokens = c.budget.token_ceiling
    with pytest.raises(BudgetStop):
        c.accept_plan(make_card(1))
    assert (await c.final_evaluation())["holdout"]["passed"]


def test_audit_benchmark_reject_all_has_full_false_alarm_rate():
    cases = json.loads((ROOT / "benchmarks/scientific-audit.json").read_text())
    report = evaluate(cases, {c["id"]: {"verdict": "REJECT"} for c in cases})
    assert report["false_alarm_rate"] == report["recall"] == 1
    assert report["citation_coverage"] == 0 and report["precision"] < 1


@pytest.mark.skipif(os.getenv("EDMA_BOOSTING_TESTS") != "1", reason="requires the versioned boosting image")
@pytest.mark.parametrize("model", ["hist_gradient_boosting", "lightgbm", "catboost", "xgboost"])
@pytest.mark.parametrize("kind", ["classification", "regression"])
@pytest.mark.asyncio
async def test_sandbox_boosters(task, tmp_path, model, kind):
    task.image = "edma-worker:0.2"
    task.kind = kind
    task.metric = "accuracy" if kind == "classification" else "rmse"
    c = Controller(task, Repository(tmp_path / "run"), DockerRunner(task.image, task.limits), Pricing(0, 0, "offline"))
    c.initialize()
    card = make_card(0)
    card.update(
        model=model,
        parameters={
            "iterations"
            if model == "catboost"
            else "max_iter"
            if model == "hist_gradient_boosting"
            else "n_estimators": 8
        },
        transforms=[
            {"op": "frequency", "inputs": ["category"], "reason": "rarity hypothesis"},
            {"op": "product", "inputs": ["x", "missing"], "reason": "interaction hypothesis"},
        ],
    )
    c.accept_plan(card)
    source = (ROOT / "src/edma/execution/standard_pipeline.py").read_text()
    checked = await c.execute(source)
    assert checked["passed"], checked["warnings"]


@pytest.mark.asyncio
async def test_scientific_rejection_cannot_be_evidence_repaired(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "fixture"))
    c.initialize()
    c.accept_plan(make_card(0))
    source = (ROOT / "src/edma/execution/standard_pipeline.py").read_text()
    await c.execute(source)
    result = c.audit(
        {
            "verdict": "REJECT",
            "issue": "scientific",
            "findings": [
                {"claim": "Changed two factors but attributed the effect to one", "evidence": ["e001.card.json"]}
            ],
            "next_action": "Plan a controlled new hypothesis",
        }
    )
    assert result == "next" and c.history[-1]["status"] == "failed"
    assert len(c.runner.calls) == 1 and c.recoveries == 0


@pytest.mark.skipif(os.getenv("EDMA_DOCKER_TESTS") != "1", reason="requires sandbox")
@pytest.mark.asyncio
async def test_crossvalidation_and_final_refit(task, tmp_path):
    task.split = "stratified_kfold"
    task.final_refit = True
    external = pd.read_csv(task.csv).drop(columns="label").iloc[:8]
    external.to_csv(tmp_path / "test.csv", index=False)
    task.test_csv = str(tmp_path / "test.csv")
    c = Controller(task, Repository(tmp_path / "run"), DockerRunner(task.image, task.limits), Pricing(0, 0, "offline"))
    c.initialize()
    card = make_card(1)
    card["parents"] = []
    c.accept_plan(card)
    source = (ROOT / "src/edma/execution/standard_pipeline.py").read_text()
    checked = await c.execute(source)
    assert checked["passed"] and len(checked["fold_values"]) == 3, checked
    for fold in (1, 2):
        metadata = c.repo.read_json(f"e001.a0.fold-{fold}.execution.json")
        assert metadata["resources"]["pipeline_fit_seconds"] >= 0
        assert c.repo.resolve(f"e001.a0.fold-{fold}.runner.json").is_file()
    refs = [f"e001.a0.{s}" for s in ("code.py", "validation.json", "execution.json", "runner.json")]
    for suffix in ("execution.json", "runner.json"):
        c.read_evidence(f"e001.a0.{suffix}")
    assert (
        c.audit({"verdict": "PASS", "findings": [{"claim": "observed", "evidence": refs}], "next_action": "retain"})
        == "next"
    )
    final = await c.final_evaluation()
    assert final["holdout"]["passed"] and final["external"]["passed"], final
    metadata = c.repo.read_json("final-external.execution.json")
    assert metadata["train_rows"] == 120
    holdout = c.repo.read_json("final-holdout.execution.json")
    assert holdout["train_rows"] == 96


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["single", "multi"])
async def test_workflow_uses_template_with_one_shared_tool_contract(task, tmp_path, mode):
    from edma.workflow import run_with_opencollab
    from support import ScriptedModel

    class DeclarativeModel(ScriptedModel):
        async def complete(self, messages, tools=None, **kwargs):
            reply = await super().complete(messages, tools, **kwargs)
            for call in reply.tool_calls:
                if call["function"]["name"] == "run_candidate":
                    payload = json.loads(call["function"]["arguments"])
                    payload.pop("source")
                    call["function"]["arguments"] = json.dumps(payload)
            return reply

    task.mode = mode
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=DeclarativeModel(mode), pricing=Pricing(0, 0, "scripted"), runner=FixtureRunner()
    )
    assert result.ok and report["application_success"] and len(report["experiments"]) == 3
    assert all(e["status"] == "accepted" for e in report["experiments"])


@pytest.mark.asyncio
async def test_safe_preflight_retry_is_bounded_and_observed(task, tmp_path):
    from edma.execution.runner import SandboxUnavailable
    from support import SOURCE

    class TransientRunner(FixtureRunner):
        checks = 0

        def run(self, **kwargs):
            self.checks += 1
            if self.checks == 1:
                raise SandboxUnavailable("temporary preflight failure")
            return super().run(**kwargs)

    runner = TransientRunner()
    c = Controller(task, Repository(tmp_path / "run"), runner, Pricing(0, 0, "fixture"))
    c.initialize()
    c.accept_plan(make_card(0))
    assert (await c.execute(SOURCE))["passed"]
    assert runner.checks == 2 and c.recoveries == 1
    assert any(e["type"] == "recovery" and e["action"] == "retry_preflight" for e in c.repo.history())


@pytest.mark.asyncio
async def test_audit_reserve_prevents_training(task, tmp_path):
    from support import SOURCE

    runner = FixtureRunner()
    c = Controller(task, Repository(tmp_path / "run"), runner, Pricing(0, 0, "fixture"))
    c.initialize()
    c.accept_plan(make_card(0))
    c.budget.tokens = c.budget.token_ceiling - 100
    with pytest.raises(BudgetStop, match="audit_reserve"):
        await c.execute(SOURCE)
    assert runner.calls == []


def test_native_request_admission_reproduces_historical_boundary():
    from opencollab.application._session_run_completion import _SessionRunCompletionMixin
    from opencollab.application._session_run_shared import _TokenBudgetStop

    class RequestBoundary:
        max_budget_tokens = 120000
        _team_budget_exhausted = None
        remaining_budget_tokens = 13815

        def _request_budget_requirements(self, *args, **kwargs):
            return 4096, 1, 20088

    with pytest.raises(_TokenBudgetStop):
        _SessionRunCompletionMixin._request_output_limit(RequestBoundary(), [], None, thinking=False)


def test_memory_preserves_active_contract_and_fixed_constraints(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "fixture"))
    c.initialize()
    card = make_card(0)
    c.accept_plan(card)
    memory = c.memory_snapshot()
    assert memory["active"]["card"] == card and memory["active"]["attempt"] == 0
    assert memory["constraints"]["seed"] == task.seed
    assert memory["constraints"]["limits"]["total_tokens"] == task.limits.total_tokens
    assert "csv" not in memory["constraints"]


@pytest.mark.asyncio
async def test_explicit_multi_auditor_ablation_has_no_llm_audit(task, tmp_path):
    from edma.workflow import run_with_opencollab
    from support import ScriptedModel

    task.audit_policy = "deterministic_ablation"
    task.limits.max_experiments = 1
    model = ScriptedModel()
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=model, pricing=Pricing(0, 0, "scripted"), runner=FixtureRunner()
    )
    assert report["application_success"] and model.audit_count == 0
    assert report["organization"] == "multi-without-auditor"
    audit = json.loads((tmp_path / "run/artifacts/e001.a0.audit.json").read_text())
    assert audit["origin"] == "controller_ablation"


def test_real_card_and_code_are_valid_hypothesis_provenance(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "fixture"))
    c.initialize()
    c.accept_plan(make_card(0))
    c.interrupted("injected development stop")
    card = make_card(1)
    card["source"] = "e001.card.json"
    assert card["source"] in c.planning_context()["available_evidence"]
    c.accept_plan(card)


@pytest.mark.asyncio
async def test_explicit_review_map_preserves_all_required_citations(task, tmp_path):
    from edma.contracts import audit_schema
    from support import SOURCE

    from opencollab.application.schema_validate import validate

    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "fixture"))
    c.initialize()
    c.accept_plan(make_card(0))
    await c.execute(SOURCE)
    reviewed = {
        key: f"e001.a0.{suffix}"
        for key, suffix in {
            "code": "code.py",
            "validation": "validation.json",
            "execution": "execution.json",
            "runner": "runner.json",
        }.items()
    }
    payload = {
        "verdict": "PASS",
        "issue": "none",
        "findings": [{"claim": "Measured execution", "evidence": ["e001.a0.code.py"]}],
        "reviewed_artifacts": reviewed,
        "next_action": "retain",
    }
    schema = audit_schema(c.current_evidence, require_issue=True, current_prefix="e001.a0")
    assert not validate(payload, schema)
    for key in ("execution", "runner"):
        c.read_evidence(reviewed[key])
    assert c.audit(payload) == "next"
    assert c.history[-1]["status"] == "accepted"
    assert c.repo.read_json("e001.a0.audit.json")["reviewed_artifacts"] == reviewed


def test_public_planning_evidence_and_live_continuation(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "fixture"))
    c.initialize()
    assert json.loads(c.read_evidence("task.json"))["target"] == task.target
    assert "columns" in json.loads(c.read_evidence("data-profile.json"))
    with pytest.raises(ValueError):
        c.read_evidence("data-manifest.json")
    assert "submit_plan" in c.continuation_directive()
    c.accept_plan(make_card(0))
    assert "e001 attempt 0" in c.continuation_directive()
