import json
import sys

import pytest
from edma.budget import BudgetStop
from edma.provider import (
    BASE_URL,
    MODEL,
    CredentialBoundary,
    ProviderFailure,
    ProviderSettings,
    create_transport,
    price_estimate,
    verify_funding,
)
from edma.study_budget import StudyLedger

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="Native OpenCollab and study ledger require Linux")


def native_http(monkeypatch, tmp_path, handler, *, phase="smoke"):
    import httpx
    import openai

    original = openai.AsyncOpenAI

    def client(**kwargs):
        return original(**kwargs, http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))

    monkeypatch.setattr(openai, "AsyncOpenAI", client)
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-test-credential-only")
    ledger = StudyLedger(tmp_path / "study.json")
    return create_transport(ProviderSettings(), tmp_path, ledger, phase, "test-run", 30000, 1)


def response(content="EDMA_OK", tool_calls=None, usage=True):
    result = {
        "id": "offline-response",
        "created": 1,
        "object": "chat.completion",
        "model": MODEL,
        "choices": [
            {
                "index": 0,
                "finish_reason": "tool_calls" if tool_calls else "stop",
                "message": {"role": "assistant", "content": content, "tool_calls": tool_calls or []},
            }
        ],
    }
    if usage:
        result["usage"] = {
            "prompt_tokens": 100,
            "completion_tokens": 20,
            "total_tokens": 120,
            "prompt_tokens_details": {"cached_tokens": 40},
            "completion_tokens_details": {"reasoning_tokens": 0},
        }
    return result


@pytest.mark.asyncio
async def test_native_official_protocol_usage_and_redaction(monkeypatch, tmp_path):
    import httpx

    seen = []

    def handler(request):
        body = json.loads(request.content)
        seen.append(body)
        assert str(request.url) == BASE_URL + "chat/completions"
        assert request.headers["authorization"] == "Bearer offline-test-credential-only"
        assert "offline-test-credential-only" not in request.content.decode()
        assert body["model"] == MODEL and body["thinking"] == {"type": "disabled"}
        assert body["max_tokens"] <= 4096
        return httpx.Response(200, json=response("Echo offline-test-credential-only"))

    transport = native_http(monkeypatch, tmp_path, handler)
    try:
        result = await transport.complete([{"role": "user", "content": "Protocol fixture"}])
        assert result.content == "Echo [REDACTED]"
        call = transport.ledger.snapshot()["calls"][0]
        assert call["usage"] == {
            "input_tokens": 100,
            "output_tokens": 20,
            "reasoning_tokens": 0,
            "cache_read_tokens": 40,
            "cache_creation_tokens": None,
        }
        assert call["provider_model"] == MODEL and call["charged_tokens"] == 120
        assert call["list_price_estimate_cny"] == pytest.approx((60 * 0.8 + 40 * 0.16 + 20 * 2) / 1e6)
        assert len(seen) == 1
    finally:
        await transport.close()


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [401, 429, 500])
async def test_provider_errors_do_not_leak_or_retry(monkeypatch, tmp_path, status):
    import httpx

    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(status, json={"error": {"message": "offline-test-credential-only"}})

    transport = native_http(monkeypatch, tmp_path, handler)
    try:
        with pytest.raises(ProviderFailure) as caught:
            await transport.complete([{"role": "user", "content": "test"}])
        assert "offline-test-credential-only" not in str(caught.value)
        assert len(seen) == 1
        assert transport.ledger.snapshot()["calls"][0]["status"] == "unreconciled"
        with pytest.raises(ProviderFailure):
            await transport.complete([{"role": "user", "content": "test"}])
        assert len(seen) == 1
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_unknown_usage_stops_further_spending(monkeypatch, tmp_path):
    import httpx

    transport = native_http(monkeypatch, tmp_path, lambda request: httpx.Response(200, json=response(usage=False)))
    try:
        with pytest.raises(ProviderFailure, match="usage"):
            await transport.complete([{"role": "user", "content": "test"}])
        assert transport.ledger.snapshot()["calls"][0]["status"] == "unreconciled"
    finally:
        await transport.close()


def test_cumulative_ledger_limits_and_interruption(tmp_path):
    ledger = StudyLedger(tmp_path / "study.json")
    identity = ledger.reserve("smoke", "one", 30000, 25000)
    with pytest.raises(BudgetStop, match="pending"):
        ledger.reserve("smoke", "two", 30000, 1)
    ledger.settle(identity, {"input_tokens": 15000, "output_tokens": 5000})
    with pytest.raises(BudgetStop, match="phase"):
        StudyLedger(ledger.path).reserve("smoke", "two", 30000, 10001)
    identity = ledger.reserve("pilot", "a", 60000, 60000)
    ledger.settle(identity, {"input_tokens": 60000, "output_tokens": 0})
    with pytest.raises(BudgetStop, match="run"):
        ledger.reserve("pilot", "a", 60000, 1)
    identity = ledger.reserve("pilot", "b", 60000, 60000)
    ledger.settle(identity, {"input_tokens": 60000, "output_tokens": 0})
    with pytest.raises(BudgetStop):
        ledger.reserve("pilot", "c", 60000, 1)
    assert ledger.snapshot()["charged_or_reserved_tokens"] == 140000


def test_funding_and_endpoint_fail_closed(tmp_path):
    with pytest.raises(ValueError):
        ProviderSettings(base_url="https://unauthorized.invalid/")
    with pytest.raises(ValueError):
        ProviderSettings(model="unauthorized-model")
    path = tmp_path / "funding.json"
    value = {
        "model": MODEL,
        "valid_until": "2099-01-01",
        "api_resource_eligible": True,
        "cash_spending_blocked": False,
        "remaining_tokens": 12000000,
    }
    path.write_text(json.dumps(value))
    with pytest.raises(ProviderFailure):
        verify_funding(path)
    value["cash_spending_blocked"] = True
    path.write_text(json.dumps(value))
    assert verify_funding(path)["confirmed_cash_charge_cny"] is None
    assert price_estimate({"input_tokens": 40000, "output_tokens": 1000, "cache_read_tokens": None}) == 0.056
    boundary = CredentialBoundary("offline-test-credential-only")
    (tmp_path / "unsafe.bin").write_bytes(b"offline-test-credential-only")
    with pytest.raises(ProviderFailure, match="credential_scan"):
        boundary.scan(tmp_path)


def test_explicit_pilot_budget_revision_retains_two_equal_group_limits(tmp_path):
    ledger = StudyLedger(tmp_path / "expanded.json", caps={"smoke": 120000, "pilot": 240000})
    assert ledger.total_cap == 360000
    for group in ("single", "multi"):
        identity = ledger.reserve("pilot", group, 120000, 120000)
        ledger.settle(identity, {"input_tokens": 120000, "output_tokens": 0})
    with pytest.raises(BudgetStop, match="scope"):
        ledger.reserve("pilot", "extra", 120001, 1)
    with pytest.raises(BudgetStop, match="phase"):
        ledger.reserve("pilot", "extra", 120000, 1)
    with pytest.raises(BudgetStop, match="mismatch"):
        StudyLedger(ledger.path).snapshot()
    assert ledger.snapshot()["charged_or_reserved_tokens"] == 240000


@pytest.mark.asyncio
async def test_native_transport_in_actual_workflow(monkeypatch, task, tmp_path):
    import httpx
    from edma.provider import PRICING
    from edma.workflow import run_with_opencollab
    from support import FixtureRunner, ScriptedModel

    scripted = ScriptedModel()

    async def handler(request):
        body = json.loads(request.content)
        reply = await scripted.complete(body["messages"], body.get("tools"))
        return httpx.Response(200, json=response(reply.content, reply.tool_calls))

    transport = native_http(monkeypatch, tmp_path, handler)
    try:
        result, report = await run_with_opencollab(
            task,
            tmp_path / "run",
            llm=transport,
            pricing=PRICING,
            runner=FixtureRunner(),
            model_settings=ProviderSettings(),
        )
        assert result.ok and report["application_success"], report
        calls = transport.ledger.snapshot()["calls"]
        assert len(calls) == len(scripted.calls)
        assert {call["stage"] for call in calls} == {"planner", "executor", "auditor"}
        assert result.tokens == len(calls) * 120
        assert (tmp_path / "run/artifacts/credential-scan.json").exists()
    finally:
        await transport.close()


def funding_file(tmp_path):
    path = tmp_path / "funding.json"
    path.write_text(
        json.dumps(
            {
                "model": MODEL,
                "valid_until": "2099-01-01",
                "api_resource_eligible": True,
                "cash_spending_blocked": True,
                "remaining_tokens": 180000,
            }
        )
    )
    return path


@pytest.mark.asyncio
async def test_live_missing_key_prevents_run(monkeypatch, task, tmp_path):
    from edma.live import run_live

    monkeypatch.delenv("OPENCOLLAB_API_KEY", raising=False)
    task.limits.total_tokens = 30000
    with pytest.raises(ProviderFailure, match="absent"):
        await run_live(
            task, tmp_path / "run", funding_file(tmp_path), "smoke", ledger=StudyLedger(tmp_path / "study.json")
        )
    assert not (tmp_path / "run").exists()


@pytest.mark.asyncio
async def test_frozen_pilot_native_entry_point_and_repeat_denial(monkeypatch, task, tmp_path):
    import httpx
    import pandas as pd
    from edma.live import freeze_pilot, run_live
    from support import FixtureRunner, ScriptedModel

    task.test_csv = str(tmp_path / "test.csv")
    task.sample_submission = str(tmp_path / "sample.csv")
    pd.read_csv(task.csv).drop(columns=task.target).head(10).to_csv(task.test_csv, index=False)
    pd.DataFrame({task.target: [0] * 10}).to_csv(task.sample_submission, index=False)
    runner = FixtureRunner()
    monkeypatch.setattr("edma.live.DockerRunner", lambda *args: runner)
    manifest = tmp_path / "freeze.json"
    frozen = freeze_pilot(task, manifest)
    scripted = ScriptedModel()

    async def handler(request):
        body = json.loads(request.content)
        reply = await scripted.complete(body["messages"], body.get("tools"))
        return httpx.Response(200, json=response(reply.content, reply.tool_calls))

    unused = native_http(monkeypatch, tmp_path, handler)
    await unused.close()
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-test-credential-only")
    ledger = StudyLedger(tmp_path / "pilot-ledger.json")
    report = await run_live(task, tmp_path / "run", funding_file(tmp_path), "pilot", ledger=ledger, freeze=manifest)
    assert report["application_success"], report
    root = tmp_path / "run"
    assert json.loads((root / "private-data/protocol.json").read_text())["id"] == frozen["split_id"]
    assert (root / "artifacts/provider-usage-final.json").is_file()
    config = json.loads((root / "artifacts/run-configuration.json").read_text())
    assert config["effective_configuration"]["model"] == MODEL
    assert config["organization_limits"]["shared_max_model_calls"] == 36
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-test-credential-only")
    with pytest.raises(BudgetStop, match="already_authorized"):
        await run_live(task, tmp_path / "repeat", funding_file(tmp_path), "pilot", ledger=ledger, freeze=manifest)
    assert not (tmp_path / "repeat").exists()
    manifest.write_text(
        manifest.read_text().replace(
            frozen["source_sha256"] if "source_sha256" in frozen else frozen["contract"]["source_sha256"], "changed"
        )
    )
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-test-credential-only")
    with pytest.raises(ValueError, match="freeze"):
        await run_live(task, tmp_path / "changed", funding_file(tmp_path), "pilot", ledger=ledger, freeze=manifest)


@pytest.mark.asyncio
async def test_timeout_is_sanitized_and_charges_remain_unknown(monkeypatch, tmp_path):
    import httpx

    def handler(request):
        raise httpx.ReadTimeout("offline-test-credential-only", request=request)

    transport = native_http(monkeypatch, tmp_path, handler)
    try:
        with pytest.raises(ProviderFailure, match="timeout") as caught:
            await transport.complete([{"role": "user", "content": "test"}])
        assert "offline-test-credential-only" not in str(caught.value)
        assert transport.ledger.snapshot()["calls"][0]["status"] == "unreconciled"
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_model_call_cap_prevents_another_physical_request(monkeypatch, tmp_path):
    import httpx

    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json=response())

    transport = native_http(monkeypatch, tmp_path, handler)
    transport.max_calls = 1
    try:
        await transport.complete([{"role": "user", "content": "one"}])
        with pytest.raises(BudgetStop, match="call_limit"):
            await transport.complete([{"role": "user", "content": "two"}])
        assert len(requests) == 1
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_compatibility_command_with_native_http_fixture(monkeypatch, tmp_path):
    import httpx
    from edma.compatibility import probe

    def handler(request):
        body = json.loads(request.content)
        assert body["thinking"] == {"type": "disabled"}
        assert body.get("tool_choice") in (None, "auto")
        names = {tool["function"]["name"] for tool in body.get("tools", [])}
        if "structured_output" in names:
            return httpx.Response(
                200,
                json=response(
                    None,
                    [
                        {
                            "id": "fixture-schema",
                            "type": "function",
                            "function": {"name": "structured_output", "arguments": '{"status":"ok","number":5}'},
                        }
                    ],
                ),
            )
        if "add" in names:
            return httpx.Response(
                200,
                json=response(
                    None,
                    [
                        {
                            "id": "fixture-add",
                            "type": "function",
                            "function": {"name": "add", "arguments": '{"a":2,"b":3}'},
                        }
                    ],
                ),
            )
        if any(m["role"] == "tool" for m in body["messages"]):
            assert any(m["role"] == "tool" and m["content"] == "5" for m in body["messages"])
            return httpx.Response(200, json=response("5"))
        return httpx.Response(200, json=response())

    unused = native_http(monkeypatch, tmp_path, handler)
    await unused.close()
    ledger = StudyLedger(tmp_path / "probe-ledger.json")
    monkeypatch.setattr("edma.compatibility.default_ledger", lambda: ledger)
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "offline-test-credential-only")
    report = await probe(tmp_path / "probe", funding_file(tmp_path))
    assert report["completed"], report
    assert len(report["checks"]) == 4 and len(ledger.snapshot()["calls"]) == 4
    assert "not exercised" in report["thinking_enabled"]


def test_console_verified_quota_does_not_claim_a_cash_block(tmp_path):
    path = funding_file(tmp_path)
    data = json.loads(path.read_text())
    data.update(
        cash_spending_blocked=False,
        resource_package_verified=True,
        verification_source="authenticated BigModel resource-package console",
    )
    path.write_text(json.dumps(data))
    checked = verify_funding(path)
    assert checked["resource_package_verified"] and not checked["cash_spending_blocked"]
    assert checked["confirmed_cash_charge_cny"] is None
    data["valid_until"] = "2000-01-01T17:14:40+08:00"
    path.write_text(json.dumps(data))
    with pytest.raises(ProviderFailure):
        verify_funding(path)


@pytest.mark.asyncio
async def test_expiry_buffer_prevents_physical_request(monkeypatch, tmp_path):
    import datetime as dt

    import httpx

    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json=response())

    transport = native_http(monkeypatch, tmp_path, handler)
    transport.authorized_until = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=30)).isoformat()
    try:
        with pytest.raises(BudgetStop, match="expiry"):
            await transport.complete([{"role": "user", "content": "test"}])
        assert not requests and not transport.ledger.snapshot()["calls"]
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_study_admission_stop_terminates_workflow_without_fake_candidate(monkeypatch, task, tmp_path):
    import httpx
    from edma.provider import PRICING
    from edma.workflow import run_with_opencollab
    from support import FixtureRunner

    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json=response())

    transport = native_http(monkeypatch, tmp_path, handler)
    existing = transport.ledger.reserve("smoke", "prior-real-run", 30000, 29900)
    transport.ledger.settle(existing, {"input_tokens": 29800, "output_tokens": 100})
    runner = FixtureRunner()
    try:
        result, report = await run_with_opencollab(
            task, tmp_path / "run", llm=transport, pricing=PRICING, runner=runner, model_settings=ProviderSettings()
        )
        assert transport.budget_stop_reason == "insufficient_input_and_output_headroom"
        assert not requests and not runner.calls
        assert not report["application_success"] and report["experiments"] == []
        assert report["stop_reason"] == transport.budget_stop_reason
        assert not list((tmp_path / "run/artifacts").glob("*.code.py"))
    finally:
        await transport.close()


def test_account_bound_keeps_unknown_usage_and_full_reservation(tmp_path):
    ledger = StudyLedger(tmp_path / "account-bound.json")
    identity = ledger.reserve("smoke", "failed", 30000, 20000)
    ledger.settle(identity, None, error="provider_error")
    with pytest.raises(ValueError):
        ledger.bound_unreported(identity, {"source": "unverified", "aggregate_unattributed_tokens": 100})
    ledger.bound_unreported(
        identity, {"source": "authenticated BigModel resource-package console", "aggregate_unattributed_tokens": 100}
    )
    call = ledger.snapshot()["calls"][0]
    assert call["status"] == "bounded_unknown" and call["charged_tokens"] == 20000
    assert "usage" not in call
    ledger.reserve("smoke", "next", 30000, 5000)
