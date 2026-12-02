"""Durable admission for explicit study authorizations; never reset prior usage."""

import contextlib
import json
import os
import time
import uuid
from pathlib import Path

from .budget import BudgetStop


class StudyLedger:
    CAPS = {"smoke": 30000, "pilot": 120000}

    def __init__(self, path: Path, *, caps=None):
        self.path = path
        self.caps = dict(caps or self.CAPS)
        if self.caps not in (
            self.CAPS,
            {"smoke": 60000, "pilot": 120000},
            {"smoke": 120000, "pilot": 120000},
            {"smoke": 120000, "pilot": 240000},
            {"smoke": 120000, "pilot": 480000},
            {"smoke": 200000, "pilot": 400000},
            {"smoke": 300000, "pilot": 900000},
        ):
            raise ValueError("unrecognized study authorization")
        self.total_cap = sum(self.caps.values())
        path.parent.mkdir(parents=True, exist_ok=True)

    @contextlib.contextmanager
    def locked(self):
        import fcntl

        fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        with os.fdopen(fd, "r+", encoding="utf-8") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            content = stream.read()
            state = json.loads(content) if content else {"authorization": self.caps, "calls": []}
            if state["authorization"] != self.caps:
                raise BudgetStop("study_authorization_mismatch")
            yield state
            stream.seek(0)
            stream.write(json.dumps(state, allow_nan=False))
            stream.truncate()
            stream.flush()
            os.fsync(stream.fileno())

    def _run_ceiling(self, phase):
        if phase == "smoke":
            return 100000 if self.total_cap in {600000, 1200000} else 30000
        return self.caps["pilot"] // 2

    def reserve(self, phase, run_id, ceiling, upper_tokens):
        if phase not in self.CAPS or not 0 < ceiling <= self._run_ceiling(phase):
            raise BudgetStop("invalid_study_scope")
        with self.locked() as state:
            calls = state["calls"]
            if any(c["status"] in {"pending", "unreconciled"} for c in calls):
                raise BudgetStop("pending_or_unknown_provider_charge_requires_reconciliation")
            if sum(c["charged_tokens"] for c in calls) + upper_tokens > self.total_cap:
                raise BudgetStop("study_total_token_limit")
            if sum(c["charged_tokens"] for c in calls if c["phase"] == phase) + upper_tokens > self.caps[phase]:
                raise BudgetStop("study_phase_token_limit")
            if sum(c["charged_tokens"] for c in calls if c["run_id"] == run_id) + upper_tokens > ceiling:
                raise BudgetStop("study_run_token_limit")
            identity = uuid.uuid4().hex
            calls.append(
                {
                    "id": identity,
                    "phase": phase,
                    "run_id": run_id,
                    "status": "pending",
                    "reserved_tokens": upper_tokens,
                    "charged_tokens": upper_tokens,
                    "started_unix": time.time(),
                }
            )
            return identity

    def settle(self, identity, usage=None, **metadata):
        with self.locked() as state:
            call = next(c for c in state["calls"] if c["id"] == identity)
            call.update(metadata)
            call["finished_unix"] = time.time()
            if usage is None:
                call["status"] = "unreconciled"
            else:
                call.update(
                    usage=usage, charged_tokens=usage["input_tokens"] + usage["output_tokens"], status="settled"
                )
                if call["charged_tokens"] > call["reserved_tokens"]:
                    call["status"] = "unreconciled"

    def bound_unreported(self, identity, evidence):
        """Host-only accounting recovery. Keep the full reservation and unknown usage."""
        delta = evidence.get("aggregate_unattributed_tokens")
        with self.locked() as state:
            call = next(c for c in state["calls"] if c["id"] == identity)
            other_unknown = any(
                c["id"] != identity and c["status"] in {"pending", "unreconciled"} for c in state["calls"]
            )
            if (
                call["status"] != "unreconciled"
                or other_unknown
                or type(delta) is not int
                or not 0 <= delta <= call["reserved_tokens"]
                or evidence.get("source") != "authenticated BigModel resource-package console"
            ):
                raise ValueError("account observation does not bound this single unresolved reservation")
            call["status"] = "bounded_unknown"
            call["account_observation"] = evidence
            call["charged_tokens"] = call["reserved_tokens"]

    def snapshot(self, run_id=None):
        with self.locked() as state:
            calls = [c.copy() for c in state["calls"] if run_id is None or c["run_id"] == run_id]
        return {
            "authorization": self.caps,
            "authorization_changes": state.get("authorization_changes", []),
            "calls": calls,
            "charged_or_reserved_tokens": sum(c["charged_tokens"] for c in calls),
        }
