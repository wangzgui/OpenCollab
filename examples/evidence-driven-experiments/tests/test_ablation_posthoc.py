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


def test_blinded_review_omits_group_and_original_audit():
    module = load("auditor_ablation_review")
    record = module.compact({
        "group": "full", "audit": {"verdict": "REJECT"},
        "checks": {"metric_recomputed": True}, "task_constraints": {"metric": "mae"},
        "hypotheses": [{"id": "e001", "card": {
            "hypothesis": "h" * 900, "rationale": "r" * 500, "audit_policy": "required"}}]})
    assert "group" not in record and "audit" not in record
    assert "audit_policy" not in record["hypotheses"][0]["specification"]
    assert record["hypotheses"][0]["text_truncated"]
    assert len(record["hypotheses"][0]["hypothesis"]) == 800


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
