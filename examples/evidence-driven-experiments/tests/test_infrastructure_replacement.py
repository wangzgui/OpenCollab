"""Offline tests of post-hoc admission; no model or network requests."""

import importlib.util
import dataclasses
import json
import sys
from pathlib import Path

import pytest

from edma.budget import BudgetStop
from edma.evaluation.ledger import EvaluationLedger

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="Native study accounting requires Linux locking")
_spec = importlib.util.spec_from_file_location(
    "replacement_harness", Path(__file__).parents[1] / "benchmarks/edma5/infrastructure_replacement.py"
)
harness = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(harness)


@pytest.fixture
def prepared(tmp_path):
    path = tmp_path / "study.json"
    original = EvaluationLedger(path, total=6200000, compatibility_cap=200000)
    with original.locked() as state:
        state.update(formal_approved=True, manifest_sha256="original-frozen")
        state["pairs"] = {"original-pair": {"finished": {"a": "completed", "b": "failed"}}}
        state["calls"].append({"id": "historical", "phase": "pilot", "run_id": "original",
                               "charged_tokens": harness.HISTORICAL_TOKENS, "status": "settled"})
    manifest = {"batch_id": "replacement", "run_root": str(tmp_path / "new-runs"), "baseline_calls": 1,
                "runs": [{"run_id": r + "-infra-replacement"} for r in harness.ORIGINAL_IDS]}
    before = json.loads(path.read_text())
    ledger = harness.ReplacementLedger(path, manifest)
    ledger.admit("supplemental-manifest")
    runs = [str(Path(manifest["run_root"]) / r["run_id"]) for r in manifest["runs"]]
    return ledger, runs, before


def test_preserves_history_and_original_authorization(prepared):
    ledger, runs, before = prepared
    for run in runs:
        ledger.begin(run)
        call = ledger.reserve("pilot", run, 200000, 100)
        ledger.settle(call, {"input_tokens": 30, "output_tokens": 20})
        ledger.finish(run, True)
    state = json.loads(ledger.path.read_text())
    assert state["calls"][:1] == before["calls"]
    assert state["pairs"] == before["pairs"] and state["authorization"] == before["authorization"]
    assert state["manifest_sha256"] == before["manifest_sha256"]
    assert not state["active_pair"]
    assert ledger.snapshot()["charged_or_reserved_tokens"] == harness.HISTORICAL_TOKENS + 150


def test_original_or_foreign_runs_cannot_request_tokens(prepared):
    ledger, runs, _ = prepared
    ledger.begin(runs[0])
    for identity in ("original", "other", runs[1]):
        with pytest.raises(BudgetStop):
            ledger.reserve("pilot", identity, 200000, 100)
    with pytest.raises(BudgetStop):
        ledger.reserve("smoke", runs[0], 50000, 100)


def test_once_only_attempt_even_without_output_directory(prepared):
    ledger, runs, _ = prepared
    ledger.begin(runs[0])
    with pytest.raises(BudgetStop, match="already_attempted"):
        ledger.begin(runs[0])
    ledger.finish(runs[0], False)
    with pytest.raises(BudgetStop):
        ledger.begin(runs[0])
    with pytest.raises(BudgetStop):
        ledger.admit("same-manifest")


def test_600K_subcap_is_checked_before_next_request(prepared):
    ledger, runs, _ = prepared
    for run in runs:
        ledger.begin(run)
        call = ledger.reserve("pilot", run, 200000, 200000)
        ledger.settle(call, {"input_tokens": 195000, "output_tokens": 5000})
    before = ledger.snapshot()
    with pytest.raises(BudgetStop, match="replacement_600K"):
        ledger.reserve("pilot", runs[-1], 200000, 1)
    assert ledger.snapshot() == before


def test_funding_facade_does_not_reset_durable_metering(prepared):
    ledger, runs, _ = prepared
    scoped = harness.FundingScope(ledger)
    assert scoped.total_cap == 600000 and ledger.total_cap == 6200000
    assert scoped.snapshot()["charged_or_reserved_tokens"] == harness.HISTORICAL_TOKENS
    ledger.begin(runs[0])
    call = scoped.reserve("pilot", runs[0], 200000, 80)
    scoped.settle(call, {"input_tokens": 40, "output_tokens": 10})
    assert scoped.snapshot()["charged_or_reserved_tokens"] == harness.HISTORICAL_TOKENS + 50


@pytest.mark.parametrize("error", ["APIConnectionError", "APITimeoutError"])
def test_unknown_usage_retains_full_reservation(prepared, error):
    ledger, runs, _ = prepared
    ledger.begin(runs[0])
    call = ledger.reserve("pilot", runs[0], 200000, 700)
    ledger.settle(call, None, error_type=error, status_code=None)
    assert harness.retain_connection_unknowns(ledger, runs[0], "manifest") == 1
    last = ledger.snapshot()["calls"][-1]
    assert last["status"] == "user_authorized_unknown" and last["charged_tokens"] == 700
    assert "usage" not in last
    ledger.finish(runs[0], False)


def test_authentication_errors_do_not_receive_connection_recovery(prepared):
    ledger, runs, _ = prepared
    ledger.begin(runs[0])
    call = ledger.reserve("pilot", runs[0], 200000, 700)
    ledger.settle(call, None, error_type="AuthenticationError", status_code=401)
    with pytest.raises(BudgetStop, match="outside_approved"):
        harness.retain_connection_unknowns(ledger, runs[0], "manifest")


@pytest.mark.parametrize("image_matches", [True, False])
def test_resolves_image_tag_without_changing_scientific_contract(task, monkeypatch, image_matches):
    task.image = "worker-tag"
    frozen = dataclasses.asdict(task)
    frozen["image"] = "sha256:frozen"
    monkeypatch.setattr(harness.Task, "load", lambda _: task)
    monkeypatch.setattr(harness.DockerRunner, "preflight", lambda _: "sha256:frozen" if image_matches else "sha256:other")
    manifest = {"tasks": {"T4": {"task_path": "unused.json", "configuration": frozen}}}
    cell = {"task": "T4", "mode": frozen["mode"]}
    if image_matches:
        assert harness.load_frozen_task(cell, manifest).image == "sha256:frozen"
    else:
        with pytest.raises(ValueError, match="worker image changed"):
            harness.load_frozen_task(cell, manifest)
