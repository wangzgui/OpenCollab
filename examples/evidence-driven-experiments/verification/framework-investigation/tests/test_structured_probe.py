"""Execute actual SDK paths; no datasets, candidate containers or live API."""

import importlib.util
from pathlib import Path

import pytest

_path = Path(__file__).parents[1] / "reproductions/structured_call_probe.py"
_spec = importlib.util.spec_from_file_location("structured_probe", _path)
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)


@pytest.mark.asyncio
@pytest.mark.parametrize("case", probe.CASES + probe.AGENT_RUN_CASES)
async def test_real_sdk_path_observations(case, tmp_path):
    row = await probe.run_case(case, tmp_path)
    assert row["workflow"]["status"] == "completed"
    assert row["after_public_cleanup_wait"]["pending_cleanup_tasks"] == 0
    assert "simulated" in row["token_kind"]
    if case in {"valid_capture", "correction_capture", "invalid_then_valid"}:
        assert row["return_value"] == {"answer": "yes"}
    if case in {"prose_without_capture", "invalid_both_passes", "budget_stop", "context_overflow", "timeout"}:
        assert row["return_value"] is None and row["at_return"]["agent_failures"] == []
    if case == "invalid_both_passes":
        assert len(row["scripted_provider_calls"]) == 4
        assert len(row["at_return"]["sessions"]) == 2
    if case == "budget_stop":
        assert row["scripted_provider_calls"] == []
        assert "budget exhausted" in row["at_return"]["sessions"][0]["terminal_reason"]
    if case == "provider_error":
        assert len(row["at_return"]["agent_failures"]) == 2
    if case == "caller_cancellation":
        assert row["caller_cancellation_propagated"]
    if case in {"invalid_schema_definition", "agent_run_reserved_capture"}:
        assert row["raised"]["type"] == "ValueError"
    if case == "broken_tool_metadata":
        assert row["at_return"]["agent_failures"][0]["exception_type"] == "ValueError"
        assert row["scripted_provider_calls"] == []
    if case in {"agent_run_budget", "agent_run_timeout"}:
        result = row["agent_run_result"]
        assert result["status"] == "stopped" and result["cleanup_complete"]
        assert result["workspace_ready"] and result["session_id"]
        assert "cleanup_completed" in [e["type"] for e in row["run_control_events"]]
    if case == "agent_run_custom_capture":
        assert row["custom_tool_payload"] == {"answer": "yes"}
        assert row["agent_run_result"]["status"] == "completed"


@pytest.mark.asyncio
async def test_public_introspection_is_a_real_counterexample_to_total_information_loss(tmp_path):
    no_capture = await probe.run_case("prose_without_capture", tmp_path / "prose")
    budget = await probe.run_case("budget_stop", tmp_path / "budget")
    # The direct result and failure list match; public Session state does not.
    assert no_capture["return_value"] is budget["return_value"] is None
    assert no_capture["at_return"]["agent_failures"] == budget["at_return"]["agent_failures"] == []
    assert no_capture["at_return"]["sessions"][0]["phase"] == "done"
    assert budget["at_return"]["sessions"][0]["phase"] == "stopped"
