"""Check post-hoc selection, paired outcomes and missing-score handling offline."""

import copy
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "replacement_analysis", Path(__file__).parents[1] / "benchmarks/edma5/replacement_analysis.py"
)
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


def example():
    targets = {"T4-r1-multi", "T5-r1-single", "T5-r1-multi"}
    rows = [
        {
            "task": task,
            "repeat": repeat,
            "mode": mode,
            "run_id": f"{task}-r{repeat}-{mode}",
            "data_hash": task,
            "split_hash": task + "-split",
            "source_sha256": "frozen",
            "task_success": f"{task}-r{repeat}-{mode}" not in targets,
            "final_holdout": None if f"{task}-r{repeat}-{mode}" in targets else 1.0,
        }
        for task in ("T1", "T2", "T3", "T4", "T5")
        for repeat in (1, 2, 3)
        for mode in ("single", "multi")
    ]
    replacements, startups = [], []
    for row in rows:
        if row["run_id"] in targets:
            replacements.append(
                {
                    **row,
                    "original_run_id": row["run_id"],
                    "run_id": row["run_id"] + "-corrected",
                    "final_holdout": 2.0,
                    "task_success": True,
                }
            )
            startups.append({**row, "original_run_id": row["run_id"], "run_id": row["run_id"] + "-startup"})
    return rows, replacements, startups


def test_adjusted_view_keeps_all_operational_failures_separately():
    original, replacement, startup = example()
    before = copy.deepcopy(original)
    views = analysis.compose_views(original, replacement, startup)
    assert original == before
    assert len(views["A-original"]) == len(views["B-infrastructure-adjusted"]) == 30
    assert len(views["C-full-operational"]) == 36
    assert sum(r["task_success"] for r in views["A-original"]) == 27
    assert sum(r["task_success"] for r in views["B-infrastructure-adjusted"]) == 30
    assert sum(r["task_success"] for r in views["C-full-operational"]) == 30


def test_failed_replacements_keep_missing_predictions():
    original, replacement, startup = example()
    replacement[0].update(final_holdout=None, task_success=False)
    views = analysis.compose_views(original, replacement, startup)
    assert sum(r["final_holdout"] is None for r in views["B-infrastructure-adjusted"]) == 1
    pairs = analysis.pairing(views["B-infrastructure-adjusted"])
    assert sum(r["winner"] is None for r in pairs) == 1


@pytest.mark.parametrize("changed", ["split_hash", "source_sha256", "data_hash", "mode"])
def test_adjustment_rejects_changed_scientific_conditions(changed):
    original, replacement, startup = example()
    replacement[0][changed] = "changed"
    with pytest.raises(AssertionError):
        analysis.compose_views(original, replacement, startup)


def test_sample_statistics_do_not_impute_zero_for_missing_scores():
    assert analysis.stats([None])["n"] == 0
    assert analysis.stats([None])["mean"] is None
    result = analysis.stats([1.0, None, 3.0])
    assert result["n"] == 2 and result["mean"] == 2.0 and result["std"] == pytest.approx(2**0.5)
    assert analysis.stats([1.0])["std"] is None


def test_full_cost_keeps_original_connection_failure_charges():
    original, replacement, startup = example()
    for row in original:
        row["charged_or_reserved_tokens"] = 100
    for row in replacement:
        row["charged_or_reserved_tokens"] = 40
    for row in startup:
        row["charged_or_reserved_tokens"] = 0
    views = analysis.compose_views(original, replacement, startup)
    costs = {name: sum(r["charged_or_reserved_tokens"] for r in rows) for name, rows in views.items()}
    assert costs == {"A-original": 3000, "B-infrastructure-adjusted": 2820, "C-full-operational": 3120}


def test_organization_summary_never_pools_different_prediction_tasks():
    rows = []
    for task in ("T1", "T4"):
        rows.append(
            {
                "task": task,
                "valid_experiments": 1,
                "planned_experiments": 1,
                "charged_or_reserved_tokens": 100,
                "wall_seconds": 2,
                "final_holdout": 1.0,
                "recovery_successful_distinct_experiments": 0,
                "recovery_distinct_experiments": 0,
                "failure_types": {},
                "stop_reason": "done",
                "role_usage": {},
                "task_success": True,
                "search_completed": False,
                "model_calls": 1,
                "reproduction": True,
                "code_repairs": 0,
                "evidence_repairs": 0,
                "identical_validated_retraining": [],
                "duplicate_proposals": 0,
                "proposal_attempts": 1,
                "native_session_count": 1,
                "context_checks": 0,
                "context_length_changes": 0,
            }
        )
    summary = analysis.summarize(rows)
    assert summary["metrics"]["final_holdout"]["mean"] is None
    assert summary["metrics"]["final_holdout"]["not_pooled_across_tasks"]
    assert summary["charged_or_reserved_tokens"] == 200
