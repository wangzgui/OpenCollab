import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from edma.budget import BudgetStop
from edma.data import prepare
from edma.evaluation.ledger import EvaluationLedger
from edma.provider import ProviderSettings, create_transport, price_estimate

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="Study ledger requires Linux file locking")


def test_grouped_cv_preserves_subject_isolation(task, tmp_path):
    frame = pd.read_csv(task.csv)
    frame["case"] = np.repeat(np.arange(30), 4)
    frame.to_csv(task.csv, index=False)
    task.split = "stratified_group_kfold"
    task.split_column = "case"
    data = prepare(task, tmp_path / "split")
    assert "case" not in data["features"]
    holdout = set(frame.iloc[data["protocol"]["holdout"]]["case"])
    seen = []
    for fold in data["protocol"]["folds"]:
        a, b = (set(frame.iloc[fold[k]]["case"]) for k in ["train", "validation"])
        assert not a & b and not a & holdout and not b & holdout
        assert set(data["y"].iloc[fold["train"]]) == {0, 1}
        seen.extend(fold["validation"])
    assert len(seen) == len(set(seen)) == len(frame) - len(data["protocol"]["holdout"])


def test_pair_admission_and_no_unauthorized_repetition(tmp_path):
    ledger = EvaluationLedger(tmp_path / "study.json", total=450000)
    with pytest.raises(BudgetStop):
        ledger.start_pair("T1-r1", ["single", "multi"], "frozen")
    with ledger.locked() as state:
        state.update(formal_approved=True, manifest_sha256="frozen")
    ledger.start_pair("T1-r1", ["single", "multi"], "frozen")
    with pytest.raises(BudgetStop):
        ledger.reserve("pilot", "foreign", 200000, 100)
    identity = ledger.reserve("pilot", "single", 200000, 100)
    ledger.settle(identity, {"input_tokens": 40, "output_tokens": 10})
    ledger.finish_run("single", "completed")
    with pytest.raises(BudgetStop):
        ledger.start_pair("T2-r1", ["other-a", "other-b"], "frozen")
    identity = ledger.reserve("pilot", "multi", 200000, 100)
    ledger.settle(identity, {"input_tokens": 40, "output_tokens": 10})
    ledger.finish_run("multi", "completed")
    with pytest.raises(BudgetStop):
        ledger.start_pair("T1-r1", ["single", "multi"], "frozen")
    with pytest.raises(BudgetStop):
        ledger.start_pair("T2-r1", ["other-a", "other-b"], "frozen")


def test_unknown_charge_stops_the_study(tmp_path):
    ledger = EvaluationLedger(tmp_path / "study.json")
    identity = ledger.reserve("smoke", "probe", 30000, 100)
    ledger.settle(identity)
    assert ledger.snapshot()["charged_or_reserved_tokens"] == 100
    with pytest.raises(BudgetStop):
        ledger.reserve("smoke", "another", 20000, 100)


def test_explicit_6200k_authorization_preserves_phase_and_run_limits(tmp_path):
    ledger = EvaluationLedger(tmp_path / "study.json", total=6200000, compatibility_cap=200000)
    assert ledger.caps == {"smoke": 200000, "pilot": 6000000}
    assert ledger._run_ceiling("smoke") == 50000
    assert ledger._run_ceiling("pilot") == 200000
    with pytest.raises(ValueError):
        EvaluationLedger(tmp_path / "over.json", total=6200001, compatibility_cap=200000)
    with pytest.raises(ValueError):
        EvaluationLedger(tmp_path / "phase.json", total=6200000, compatibility_cap=200001)


@pytest.mark.asyncio
@pytest.mark.parametrize("fail_at", [None, "single", "multi"])
async def test_pair_credentials_are_ephemeral_and_available_to_both_runs(task, tmp_path, monkeypatch, fail_at):
    import dataclasses
    import os

    from edma.contracts import file_hash
    from edma.evaluation import study

    task_path = tmp_path / "task.json"
    task_path.write_text(json.dumps(dataclasses.asdict(task)))
    cells = [{"run_id": name, "task": "T1", "mode": name, "repeat": 1} for name in ("single", "multi")]
    manifest = {
        "ready_for_formal": True, "source_sha256": "frozen", "frozen_version": "test-only",
        "provider": ProviderSettings(model="glm-4.6v").public(), "controller_versions": {},
        "tasks": {"T1": {"files": {}, "task_path": str(task_path),
                          "configuration": {"image": "offline-image"}, "split_sha256": "split"}},
        "runs": cells, "pairs": [{"pair_id": "T1-r1", "run_ids": ["single", "multi"]}],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    ledger = EvaluationLedger(tmp_path / "ledger.json", total=450000)
    with ledger.locked() as state:
        state.update(formal_approved=True, manifest_sha256=file_hash(path))
    monkeypatch.setattr(study, "source_identity", lambda: "frozen")
    monkeypatch.setattr(study, "controller_versions", lambda: {})
    monkeypatch.setattr(study, "verify_funding", lambda *a, **kw: {})
    monkeypatch.setattr(study.DockerRunner, "preflight", lambda self: "offline-image")
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-pair-test-value")
    seen = []

    async def offline_execute(task, output, *args, **kwargs):
        # Simulate the real create_transport environment-consuming boundary.
        assert os.environ.pop("OPENCOLLAB_API_KEY") == "offline-pair-test-value"
        assert "OPENCOLLAB_API_KEY" not in os.environ
        seen.append(task.mode)
        if task.mode == fail_at:
            raise RuntimeError("offline execution failure")
        private = output / "private-data"
        private.mkdir(parents=True)
        (private / "protocol.json").write_text(json.dumps({"id": "split"}))
        return {"application_success": False, "stop_reason": "offline-test"}

    monkeypatch.setattr(study, "execute", offline_execute)
    if fail_at:
        with pytest.raises(RuntimeError, match="offline execution failure"):
            await study.run_next_pair(path, tmp_path / "runs", tmp_path / "funding.json", ledger)
        assert seen == (["single"] if fail_at == "single" else ["single", "multi"])
        assert json.loads(ledger.path.read_text())["active_pair"] is not None
    else:
        result = await study.run_next_pair(path, tmp_path / "runs", tmp_path / "funding.json", ledger)
        assert result["pair"] == "T1-r1" and seen == ["single", "multi"]
        assert json.loads(ledger.path.read_text())["active_pair"] is None
    assert "OPENCOLLAB_API_KEY" not in os.environ
    assert len(ledger.snapshot()["calls"]) == 0


@pytest.mark.asyncio
async def test_glm46v_native_wire_identity_and_pricing(monkeypatch, tmp_path):
    import httpx
    import openai
    from test_provider import response

    original = openai.AsyncOpenAI
    seen = []

    def handler(request):
        body = json.loads(request.content)
        seen.append(body)
        assert body["model"] == "glm-4.6v" and body["thinking"] == {"type": "disabled"}
        assert body["temperature"] == 0
        payload = response()
        payload["model"] = "glm-4.6v"
        return httpx.Response(200, json=payload)

    monkeypatch.setattr(
        openai,
        "AsyncOpenAI",
        lambda **kw: original(**kw, http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler))),
    )
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-evaluation-test-credential")
    settings = ProviderSettings(model="glm-4.6v")
    ledger = EvaluationLedger(tmp_path / "study.json")
    transport = create_transport(settings, tmp_path, ledger, "smoke", "probe", 30000, 0.18)
    try:
        result = await transport.complete([{"role": "user", "content": "Offline fixture"}])
        assert result.provider_model == "glm-4.6v"
        assert len(seen) == 1
        call = ledger.snapshot()["calls"][0]
        assert call["list_price_estimate_cny"] == pytest.approx((60 + 40 * 0.2 + 20 * 3) / 1e6)
        assert settings.pricing.output_per_million == 6
        assert price_estimate(
            {"input_tokens": 32000, "output_tokens": 200, "cache_read_tokens": 0}, "glm-4.6v"
        ) == pytest.approx(0.0652)
    finally:
        await transport.close()


def test_empty_study_preserves_all_missing_cells(tmp_path):
    from edma.evaluation.metrics import aggregate

    manifest = {
        "tasks": {f"T{i}": {"configuration": {"metric": "mae"}} for i in range(1, 6)},
        "runs": [
            {"task": f"T{i}", "repeat": r, "mode": m, "run_id": f"T{i}-{r}-{m}"}
            for i in range(1, 6)
            for r in range(1, 4)
            for m in ["single", "multi"]
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    summary = aggregate(path, tmp_path / "runs", tmp_path / "analysis")
    assert summary == {"scheduled": 30, "observed": 0, "not_run": 30}
    rows = pd.read_csv(tmp_path / "analysis/summary_by_task.csv")
    assert len(rows) == 10 and rows.observed.sum() == 0
    values = json.loads((tmp_path / "analysis/summary_by_task.json").read_text())
    assert all(v["metrics"]["final_holdout"]["mean"] is None for v in values)
    organization = pd.read_csv(tmp_path / "analysis/summary_by_organization.csv")
    assert organization.tokens_per_valid_experiment.isna().all()


def test_external_probability_adapter_restores_original_order(tmp_path):
    from edma.evaluation.delivery import external_delivery
    from edma.memory import Repository

    folder = tmp_path / "data"
    folder.mkdir()
    pd.DataFrame({"id": [2, 1], "Machine failure": [0, 0]}).to_csv(folder / "original-submission.csv", index=False)
    pd.DataFrame({"id": [1, 2], "probability_0": [0.8, 0.1], "probability_1": [0.2, 0.9]}).to_csv(
        folder / "prediction.csv", index=False
    )
    repo = Repository(tmp_path / "run")
    repo.publish("final-external.submission.csv", source=folder / "prediction.csv")
    result = external_delivery(repo.root, "T3", folder / "train.csv")
    assert result["passed"]
    out = pd.read_csv(repo.root / "artifacts/benchmark-external.submission.csv")
    assert out.id.tolist() == [2, 1] and out["Machine failure"].tolist() == [0.9, 0.2]


def test_model_specific_funding_has_no_air_fallback(tmp_path):
    import datetime as dt

    from edma.provider import ProviderFailure, verify_funding

    path = tmp_path / "funding.json"
    record = {
        "model": "glm-4.6v",
        "study": "edma5",
        "authorized_study_tokens": 150000,
        "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "valid_until": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)).isoformat(),
        "api_resource_eligible": True,
        "resource_package_user_confirmed": True,
        "remaining_tokens": 6000000,
        "cash_spending_blocked": False,
    }
    path.write_text(json.dumps(record))
    funding = verify_funding(path, required_tokens=150000, model="glm-4.6v")
    assert funding["model"] == "glm-4.6v" and not funding["cash_spending_blocked"]
    record["model"] = "glm-4.5-air"
    path.write_text(json.dumps(record))
    with pytest.raises(ProviderFailure):
        verify_funding(path, required_tokens=150000, model="glm-4.6v")


@pytest.mark.asyncio
async def test_external_metrics_keep_zero_and_metric_direction(task, tmp_path):
    from edma.budget import Pricing
    from edma.contracts import file_hash
    from edma.evaluation.metrics import extract_run
    from edma.memory import Repository
    from edma.workflow import run_with_opencollab
    from support import FixtureRunner, ScriptedModel

    task.kind, task.metric = "regression", "mae"
    task.limits.max_experiments = 1
    root = tmp_path / "fixture-run"
    await run_with_opencollab(
        task,
        root,
        llm=ScriptedModel(),
        runner=FixtureRunner(),
        pricing=Pricing(0, 0, "TEST ONLY"),
        run_metadata={
            "provider": {"model": "TEST ONLY"},
            "source_sha256": "fixture",
            "data_sha256": file_hash(Path(task.csv)),
        },
    )
    repo = Repository(root, create=False)
    repo.publish(
        "provider-usage-final.json",
        {
            "calls": [
                {
                    "status": "settled",
                    "charged_tokens": 120,
                    "list_price_estimate_cny": 0,
                    "usage": {"input_tokens": 100, "output_tokens": 20},
                    "seconds": 0.1,
                }
            ]
        },
    )
    row = extract_run(root, {"task": "T1", "repeat": 1, "mode": "multi", "run_id": "fixture"}, reference={"holdout": 2})
    assert row["final_holdout"] == 0 and row["baseline_improvement"] == 2
    assert row["generalization_gap"] == 0 and row["tokens_per_valid_experiment"] == 120
    assert row["reasoning_tokens"] is None
