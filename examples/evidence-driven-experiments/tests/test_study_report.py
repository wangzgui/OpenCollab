"""Fabricated report fixtures test aggregation only; never published as pilot evidence."""

import json

import pytest
from edma.memory import Repository
from edma.study_report import compare


def fixture_repository(path, mode, *, split="fixture-split"):
    repo = Repository(path)
    config = {
        "provider": {"model": "TEST ONLY"},
        "source_sha256": "fixture-source",
        "controller_versions": {},
        "image_id": "TEST_DOUBLE",
        "data_sha256": "fixture-data",
        "pilot_manifest_sha256": "fixture-freeze",
    }
    repo.publish("run-configuration.json", config)
    repo.publish(
        "provider-usage-final.json",
        {
            "calls": [
                {
                    "status": "settled",
                    "stage": mode,
                    "charged_tokens": 120,
                    "provider_model": "TEST ONLY",
                    "usage": {
                        "input_tokens": 100,
                        "output_tokens": 20,
                        "reasoning_tokens": None,
                        "cache_read_tokens": 40,
                        "cache_creation_tokens": None,
                    },
                    "list_price_estimate_cny": 0.001,
                }
            ]
        },
    )
    repo.publish("e001.a0.execution.json", {"resources": {"pipeline_fit_seconds": 0.5}})
    (path / "private-data").mkdir()
    (path / "private-data/protocol.json").write_text(json.dumps({"id": split}))
    report = {
        "task": {"mode": mode},
        "application_success": True,
        "external_prediction_success": True,
        "submission_success": True,
        "stop_reason": "fixture",
        "budget": {"wall_seconds": 1, "execution_seconds": 0.6},
        "experiments": [{"status": "accepted", "value": 0.7, "attempts": [{}]}],
        "final": {"holdout": {"value": 0.65}},
    }
    (path / "summary.json").write_text(json.dumps(report))


def test_pilot_aggregation_preserves_unknown_billing_and_optional_usage(tmp_path):
    fixture_repository(tmp_path / "single", "single")
    fixture_repository(tmp_path / "multi", "multi")
    record = compare(tmp_path / "single", tmp_path / "multi", tmp_path / "comparison")
    single = record["single"]
    assert single["input_tokens"] == 100 and single["output_tokens"] == 20
    assert single["charged_or_reserved_tokens"] == 120 and single["reasoning_tokens"] is None
    assert single["confirmed_cash_charge_cny"] is None and single["actual_package_consumption"] is None
    assert single["pipeline_fit_seconds"]["search"] == 0.5
    assert single["reproduction"] == "not run"
    assert single["usage_by_stage"]["single"]["model_calls"] == 1
    assert (tmp_path / "comparison/comparison.md").is_file()


def test_mismatched_data_split_cannot_be_reported_as_controlled_comparison(tmp_path):
    fixture_repository(tmp_path / "single", "single")
    fixture_repository(tmp_path / "multi", "multi", split="different-split")
    with pytest.raises(ValueError, match="controls differ"):
        compare(tmp_path / "single", tmp_path / "multi", tmp_path / "comparison")
    assert not (tmp_path / "comparison").exists()
