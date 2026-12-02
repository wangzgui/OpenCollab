"""BigModel admission, credential boundary and telemetry around the native SDK client."""

from __future__ import annotations

import dataclasses
import datetime as dt
import json
import logging
import os
import re
import time
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from .budget import BudgetStop, Pricing
from .contracts import canonical

MODEL = "glm-4.5-air"
BASE_URL = "https://open.bigmodel.cn/api/paas/v4/"
PRICE_SOURCE = "https://docs.bigmodel.cn/cn/guide/start/pricing.md"
PRICING = Pricing(1.2, 8.0, PRICE_SOURCE + " (2026-12-01; maximum published tier)", "CNY")


class ProviderFailure(RuntimeError):
    """Safe failure with no raw HTTP body, headers or exception chaining."""


class CredentialBoundary:
    def __init__(self, secret):
        self._secret = secret
        self._parts = [secret, *secret.split(".")]

    def clean(self, text):
        for value in self._parts:
            if len(value) >= 8:
                text = text.replace(value, "[REDACTED]")
        return re.sub(r"\b[0-9a-fA-F]{32}\.[A-Za-z0-9_-]{12,}\b", "[REDACTED]", text)

    def scan(self, directory):
        # Scan bytes, including binary artifacts, without printing any matching text.
        needles = [part.encode() for part in self._parts if len(part) >= 8]
        for path in Path(directory).rglob("*"):
            if path.is_file() and not path.is_symlink():
                overlap = b""
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        block = overlap + chunk
                        if any(value in block for value in needles):
                            raise ProviderFailure("credential_scan_failed; quarantine outputs before publication")
                        overlap = block[-max(map(len, needles)) :]
        return {"passed": True, "scope": "run files scanned for active credential and its components"}


@dataclass(frozen=True)
class ProviderSettings:
    model: str = MODEL
    base_url: str = BASE_URL
    thinking: bool = False
    temperature: float = 0.0
    max_output_tokens: int = 4096
    timeout_seconds: float = 90.0

    def __post_init__(self):
        if self.model not in {MODEL, "glm-4.6v"} or self.base_url != BASE_URL:
            raise ValueError("only the authorized BigModel official model and endpoint are allowed")
        if self.temperature != 0.0 or not 128 <= self.max_output_tokens <= 4096:
            raise ValueError("pilot uses temperature 0 and 128..4096 output tokens")
        if not 1 <= self.timeout_seconds <= 180:
            raise ValueError("provider timeout must be 1..180 seconds")

    @property
    def pricing(self):
        if self.model == "glm-4.6v":
            return Pricing(2.0, 6.0, PRICE_SOURCE + " (2026-12-02; maximum published tier)", "CNY")
        return PRICING

    def native_config(self):
        return {
            "wire_protocol": "chat_completions",
            "thinking": self.thinking,
            "thinking_params": {"thinking": {"type": "enabled" if self.thinking else "disabled"}},
            "temperature": self.temperature,
            "max_output_tokens": self.max_output_tokens,
            "context_window": 128000,
            "llm_timeout": self.timeout_seconds,
            "llm_connect_timeout": 15,
            "llm_max_retries": 0,
            "llm_stream_chat": False,
            "provider_error_time_budget": 0,
        }

    def public(self):
        return {
            **dataclasses.asdict(self),
            "provider": "openai",
            "wire_protocol": "chat_completions",
            "tool_choice_policy": "auto; none requests omit tools",
            "input_admission": "native conservative request estimate + 10% + 256 tokens",
            "native_config": self.native_config(),
            "pricing": dataclasses.asdict(self.pricing),
        }


def verify_funding(path, *, required_tokens=150000, model=MODEL):
    """User confirmation is required; public docs cannot verify account entitlements."""
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
        if model == "glm-4.6v":
            if value.get("study") != "edma5" or value.get("authorized_study_tokens") != required_tokens:
                raise ValueError("EDMA-5 requires independent funding confirmation")
            observed = dt.datetime.fromisoformat(value["checked_at"])
            age = (dt.datetime.now(dt.timezone.utc) - observed).total_seconds()
            if not 0 <= age <= 86400:
                raise ValueError("resource confirmation is stale")
        elif required_tokens in {600000, 1200000}:
            if value.get("study") != "v0.2" or value.get("authorized_study_tokens") != required_tokens:
                raise ValueError("V0.2 requires independent funding confirmation")
            observed = dt.datetime.fromisoformat(value["checked_at"])
            age = (dt.datetime.now(dt.timezone.utc) - observed).total_seconds()
            if not 0 <= age <= 86400:
                raise ValueError("resource confirmation is stale")
        expires = dt.datetime.fromisoformat(value["valid_until"])
        if len(value["valid_until"]) == 10:
            expires = expires.replace(hour=23, minute=59, second=59, tzinfo=dt.timezone(dt.timedelta(hours=8)))
        verified_package = (
            value.get("resource_package_verified") is True
            and value.get("verification_source") == "authenticated BigModel resource-package console"
        )
        user_confirmed_package = (
            (model == "glm-4.6v" or required_tokens in {600000, 1200000})
            and value.get("resource_package_user_confirmed") is True
        )
        if (
            value["model"] != model
            or value["api_resource_eligible"] is not True
            or not (value.get("cash_spending_blocked") is True or verified_package or user_confirmed_package)
            or value["remaining_tokens"] < required_tokens
            or expires.tzinfo is None
            or expires <= dt.datetime.now(dt.timezone.utc)
        ):
            raise ValueError
    except (ValueError, KeyError, TypeError, OSError):
        raise ProviderFailure("funding_confirmation_missing_or_invalid; verify package and cash controls") from None
    return {
        "source": "current local user package confirmation"
        if user_confirmed_package
        else "authenticated console verification"
        if verified_package
        else "local user attestation",
        "model": model,
        "valid_until": expires.isoformat(),
        "remaining_tokens_at_confirmation": value["remaining_tokens"],
        "remaining_tokens_kind": value.get("remaining_tokens_kind", "reported_balance"),
        "api_resource_eligible": True,
        "cash_spending_blocked": value.get("cash_spending_blocked") is True,
        "resource_package_verified": verified_package,
        "resource_package_user_confirmed": user_confirmed_package,
        "billing_basis": "applicable resource package confirmed within study cap"
        if verified_package or user_confirmed_package
        else "user attestation",
        "actual_package_consumption": None,
        "confirmed_cash_charge_cny": None,
    }


def usage_record(usage):
    if usage is None or getattr(usage, "estimated", True):
        return None
    record = {
        name: getattr(usage, name, None)
        for name in ("input_tokens", "output_tokens", "reasoning_tokens", "cache_read_tokens", "cache_creation_tokens")
    }
    if any(type(record[name]) is not int or record[name] < 0 for name in ("input_tokens", "output_tokens")):
        return None
    # Missing optional fields are unknown, not a measured zero.
    raw = getattr(usage, "raw_usage", {}) or {}
    if any(type(raw.get(name)) is not int for name in ("prompt_tokens", "completion_tokens", "total_tokens")):
        return None
    if "reasoning_tokens" not in (raw.get("completion_tokens_details") or {}):
        record["reasoning_tokens"] = None
    else:
        record["reasoning_tokens"] = raw["completion_tokens_details"]["reasoning_tokens"]
    if "cached_tokens" not in (raw.get("prompt_tokens_details") or {}) and "prompt_cache_hit_tokens" not in raw:
        record["cache_read_tokens"] = None
    if "cache_creation_input_tokens" not in raw:
        record["cache_creation_tokens"] = None
    if any(v is not None and (type(v) is not int or v < 0) for v in record.values()):
        return None
    if record["cache_read_tokens"] is not None and record["cache_read_tokens"] > record["input_tokens"]:
        return None
    if raw.get("total_tokens", record["input_tokens"] + record["output_tokens"]) != (
        record["input_tokens"] + record["output_tokens"]
    ):
        return None
    return record


def price_estimate(usage, model=MODEL):
    incoming, outgoing = usage["input_tokens"], usage["output_tokens"]
    input_rate, output_rate, cache_rate = (
        (0.8, 2 if outgoing < 200 else 6, 0.16) if incoming < 32000 else (1.2, 8, 0.24)
    )
    if model == "glm-4.6v":
        input_rate, output_rate, cache_rate = (1, 3, 0.2) if incoming < 32000 else (2, 6, 0.4)
    elif model != MODEL:
        raise ValueError("unapproved pricing model")
    cached = usage["cache_read_tokens"]
    cached = min(incoming, cached) if isinstance(cached, int) else 0
    return ((incoming - cached) * input_rate + cached * cache_rate + outgoing * output_rate) / 1_000_000


class SafeTransport:
    """Delegate protocol/accounting to OpenCollab; authorize each call before network I/O."""

    def __init__(self, native, settings, boundary, ledger, phase, run_id, ceiling, max_cost, max_calls=36):
        self.native, self.settings, self.boundary, self.ledger = native, settings, boundary, ledger
        self.phase, self.run_id, self.ceiling, self.max_cost = phase, run_id, ceiling, max_cost
        self.stopped = False
        self.max_calls = max_calls
        self.stage = "unassigned"
        self.authorized_until = None
        self.budget_stop_reason = None

    def raise_if_stopped(self):
        if self.budget_stop_reason:
            raise BudgetStop(self.budget_stop_reason)
        if self.stopped:
            raise ProviderFailure("provider_stopped_after_failure")

    def set_stage(self, stage):
        self.stage = stage

    def __getattr__(self, name):
        # Preserve native admission and usage-settlement capability markers.
        return getattr(self.native, name)

    async def complete(self, messages, tools=None, **kwargs):
        self.raise_if_stopped()
        try:
            return await self._complete(messages, tools, **kwargs)
        except BudgetStop as exc:
            self.budget_stop_reason = str(exc)
            raise

    async def _complete(self, messages, tools=None, **kwargs):
        if self.stopped:
            raise ProviderFailure("provider_stopped_after_failure")
        if (
            self.authorized_until
            and (dt.datetime.fromisoformat(self.authorized_until) - dt.datetime.now(dt.timezone.utc)).total_seconds()
            < self.settings.timeout_seconds + 5
        ):
            raise BudgetStop("resource_package_expired_or_too_close_to_expiry")
        # BigModel documents only auto. Keep SDK capture/validation semantics,
        # while avoiding unsupported required/named choices on the wire.
        if kwargs.get("tool_choice") == "none":
            tools = None
            kwargs["tool_choice"] = None
        elif tools:
            kwargs["tool_choice"] = "auto"
        payload = canonical({"messages": messages, "tools": tools})
        if self.boundary.clean(payload) != payload:
            raise ProviderFailure("credential_detected_in_outbound_model_payload")
        kwargs["thinking"] = self.settings.thinking
        kwargs["thinking_params"] = self.settings.native_config()["thinking_params"]
        kwargs["temperature"] = self.settings.temperature
        output_cap = min(
            kwargs.get("max_output_tokens") or self.settings.max_output_tokens, self.settings.max_output_tokens
        )
        all_calls = self.ledger.snapshot()["calls"]
        run_calls = [c for c in all_calls if c["run_id"] == self.run_id]
        if len(run_calls) >= self.max_calls:
            raise BudgetStop("run_model_call_limit")
        authorized = int(
            Decimal(str(self.max_cost)) * 1_000_000 / Decimal(str(self.settings.pricing.output_per_million))
        )
        remaining = min(
            min(authorized, self.ceiling) - sum(c["charged_tokens"] for c in run_calls),
            self.ledger.caps[self.phase] - sum(c["charged_tokens"] for c in all_calls if c["phase"] == self.phase),
            self.ledger.total_cap - sum(c["charged_tokens"] for c in all_calls),
        )
        estimate = self.native.estimate_request_tokens(
            messages, tools, thinking=self.settings.thinking, thinking_params=kwargs["thinking_params"]
        )
        input_reservation = (estimate * 11 + 9) // 10 + 256
        output_cap = min(output_cap, remaining - input_reservation)
        if output_cap < 128:
            raise BudgetStop("insufficient_input_and_output_headroom")
        kwargs["max_output_tokens"] = output_cap
        upper = input_reservation + output_cap
        identity = self.ledger.reserve(self.phase, self.run_id, self.ceiling, upper)
        started = time.monotonic()
        try:
            response = await self.native.complete(messages, tools, **kwargs)
        except BaseException as exc:
            self.stopped = True
            status = getattr(exc, "status_code", None)
            category = (
                "rate_limit"
                if status == 429
                else "authentication"
                if status in {401, 403}
                else ("timeout" if "timeout" in type(exc).__name__.lower() else "provider_error")
            )
            measured_error = usage_record(getattr(exc, "usage", None))
            self.ledger.settle(
                identity,
                None,
                reported_partial_usage=measured_error,
                error_type=type(exc).__name__,
                status_code=status,
                error=category,
                stage=self.stage,
                seconds=time.monotonic() - started,
            )
            if not isinstance(exc, Exception):
                raise
            raise ProviderFailure(category + "; inspect usage ledger; no automatic retry or model fallback") from None
        measured = usage_record(response.usage)
        provider_model = response.provider_model
        if provider_model is not None:
            provider_model = self.boundary.clean(provider_model)
        self.ledger.settle(
            identity,
            measured,
            context_characters={
                role: sum(len(canonical(m)) for m in messages if m.get("role") == role)
                for role in ("system", "user", "assistant", "tool")
            },
            tool_schema_characters=len(canonical(tools)),
            native_input_estimate=estimate,
            input_reservation=input_reservation,
            max_output_tokens=output_cap,
            stage=self.stage,
            provider_model=provider_model,
            seconds=time.monotonic() - started,
            list_price_estimate_cny=price_estimate(measured, self.settings.model) if measured else None,
        )
        response.content = self.boundary.clean(response.content) if response.content else response.content
        response.reasoning = self.boundary.clean(response.reasoning) if response.reasoning else response.reasoning
        # Scrub all provider-controlled fields before native Trace sees the response.
        for name in ("tool_calls", "provider_items", "provider_state", "transport_timing"):
            data = getattr(response, name, None)
            if data is not None:
                setattr(response, name, json.loads(self.boundary.clean(json.dumps(data))))
        response.provider_model = provider_model
        response.usage.raw_usage = {
            key: val
            for key, val in (response.usage.raw_usage or {}).items()
            if key
            in {
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
                "prompt_tokens_details",
                "completion_tokens_details",
                "prompt_cache_hit_tokens",
                "prompt_cache_miss_tokens",
            }
            and isinstance(val, (int, dict))
        }
        response.usage.raw_usage = json.loads(self.boundary.clean(json.dumps(response.usage.raw_usage)))
        if measured is None or self.ledger.snapshot(self.run_id)["calls"][-1]["status"] != "settled":
            self.stopped = True
            raise ProviderFailure("missing_or_excess_usage; billing reconciliation required")
        if provider_model != self.settings.model:
            self.stopped = True
            raise ProviderFailure("unexpected_provider_model; no fallback authorized")
        return response

    async def close(self):
        await self.native.close()


def create_transport(settings, workspace, ledger, phase, run_id, ceiling, max_cost):
    from opencollab import OpenCollab

    secret = os.environ.pop("OPENCOLLAB_API_KEY", "")
    if not secret:
        raise ProviderFailure("OPENCOLLAB_API_KEY is absent; configure a newly rotated key locally")
    boundary = CredentialBoundary(secret)
    for name in ("openai", "httpx", "httpcore"):
        logging.getLogger(name).disabled = True
    os.environ.pop("OPENAI_LOG", None)
    client = OpenCollab(
        workspace, model=settings.model, provider="openai", api_key=secret,
        base_url=settings.base_url, config=settings.native_config()
    )
    native = client.create_model_client()
    transport = SafeTransport(native, settings, boundary, ledger, phase, run_id, ceiling, max_cost)
    transport.effective_configuration = dict(client.configuration)
    return transport
