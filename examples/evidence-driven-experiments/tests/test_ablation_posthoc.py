import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


def load(name):
    path = Path(__file__).parents[1] / "benchmarks" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_posthoc_statistics_preserve_missing_and_sample_size():
    module = load("auditor_ablation_analysis")
    assert module.stats([None, float("nan")])["mean"] is None
    assert module.stats([3])["sample_sd"] is None
    assert module.stats([1, 3, None]) == {
        "n": 2, "mean": 2, "sample_sd": 2 ** 0.5, "median": 2, "min": 1, "max": 3}


def test_independent_review_detects_subject_and_time_overlap():
    import pandas as pd

    module = load("auditor_ablation_analysis")
    raw = pd.DataFrame({"subject": [1, 1, 2, 3], "time": ["2020-01-01", "2020-01-02",
                                                          "2020-01-02", "2020-01-03"]})
    split = {"train": [0], "validation": [1, 2], "holdout": [3],
             "folds": [{"train": [0], "validation": [1, 3]}]}
    checks = module.independent_partition_checks(raw, split, {"split": "group", "split_column": "subject"})
    assert not checks["group_overlap_zero"]
    assert not checks["cv_group_overlap_zero"] and not checks["cv_holdout_isolated"]
    split = {"train": [0, 1], "validation": [2], "holdout": [3]}
    assert not module.independent_partition_checks(raw, split, {"split": "time", "split_column": "time"})[
        "chronological_order"]


def test_continuation_never_replays_completed_or_unfinished_attempt(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "benchmarks"))
    module = load("auditor_ablation_continue")
    protocol = {"runs": [{"run_id": "one"}, {"run_id": "two"}]}
    folder = tmp_path / "runs/one"
    folder.mkdir(parents=True)
    (folder / "study-outcome.json").write_text("{}")
    assert module.remaining_cells(protocol, tmp_path) == [{"run_id": "two"}]
    (tmp_path / "runs/two").mkdir()
    with pytest.raises(ValueError, match="attempted cell"):
        module.remaining_cells(protocol, tmp_path)


def test_unknown_connection_keeps_reservation_and_does_not_invent_usage(tmp_path, monkeypatch):
    import json

    from edma.ablation_ledger import AblationLedger
    from edma.budget import BudgetStop

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "benchmarks"))
    module = load("auditor_ablation_continue")
    history = tmp_path / "old.json"
    history.write_text(json.dumps({"calls": [{"charged_tokens": 3028005}]}))
    ledger = AblationLedger(tmp_path / "new.json", history)
    call = ledger.reserve("pilot", "new-run", 100000, 9000)
    ledger.settle(call, None, error_type="APIConnectionError")
    module.acknowledge(ledger, {"user_approved": True}, 401)
    recorded = ledger.snapshot()["calls"][0]
    assert recorded["charged_tokens"] == recorded["reserved_tokens"] == 9000
    assert recorded["status"] == "user_authorized_unknown" and "usage" not in recorded
    other = ledger.reserve("pilot", "other-run", 100000, 1000)
    ledger.settle(other, None, error_type="OtherFailure")
    with pytest.raises(BudgetStop, match="outside_approved"):
        module.acknowledge(ledger, {"user_approved": True}, 401)


def test_blinded_review_omits_group_and_original_audit():
    import sys

    sys.path.insert(0, str(Path(__file__).parents[1] / "benchmarks"))
    module = load("auditor_ablation_review")
    record = module.compact({
        "group": "full", "audit": {"verdict": "REJECT"},
        "checks": {"metric_recomputed": True}, "task_constraints": {"metric": "mae"},
        "selected_experiment": "e001", "validation_warnings": ["review repeated entities"],
        "hypotheses": [{"id": "e001", "card": {
            "hypothesis": "h" * 900, "rationale": "r" * 500, "audit_policy": "required",
            "preprocessing": {"numeric_imputation": "median"}}}]})
    assert "group" not in record and "audit" not in record
    assert "audit_policy" not in record["hypotheses"][0]["specification"]
    assert record["hypotheses"][0]["text_truncated"]
    assert len(record["hypotheses"][0]["hypothesis"]) == 800
    assert record["hypotheses"][0]["specification"]["preprocessing"] == {"numeric_imputation": "median"}
    assert record["selected_experiment"] == "e001" and record["validation_warnings"] == ["review repeated entities"]


@pytest.mark.asyncio
async def test_posthoc_submission_stops_without_changing_original_run():
    module = load("auditor_ablation_review")
    tool = module.Submission()
    seen = []
    runtime = SimpleNamespace(observations=SimpleNamespace(record_submission=seen.append))
    payload = {"verdict": "PASS", "findings": [], "limitations": "summary only"}
    assert await tool.execute_with_runtime(payload, runtime) == "Review recorded."
    assert tool.payload == payload and tool.terminal_capture_accepted
    assert len(seen) == 1


@pytest.mark.asyncio
async def test_posthoc_capture_rejects_unsupported_evidence():
    module = load("auditor_ablation_review")
    tool = module.Submission()
    result = await tool.execute_with_runtime({"verdict": "FLAG", "findings": [
        {"claim": "unsupported", "evidence": ["invented_file"], "remedy": "check"}],
        "limitations": "none"}, SimpleNamespace())
    assert result.startswith("Validation failed")
    assert tool.payload is None and not tool.terminal_capture_accepted
