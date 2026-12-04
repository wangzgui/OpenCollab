"""Independent incremental authorization anchored to the unchanged EDMA-5 ledger."""

import contextlib
import hashlib
import json
from pathlib import Path

from .budget import BudgetStop
from .study_budget import StudyLedger


class AblationLedger(StudyLedger):
    CAPS = {"smoke": 50000, "pilot": 3000000, "review": 100000}

    def __init__(self, path, historical_path):
        self.path = Path(path)
        self.historical_path = Path(historical_path)
        self.caps = dict(self.CAPS)
        self.total_cap = sum(self.caps.values())
        history = json.loads(self.historical_path.read_text())
        self.historical_tokens = sum(c["charged_tokens"] for c in history["calls"])
        self.historical_hash = hashlib.sha256(self.historical_path.read_bytes()).hexdigest()
        if self.historical_tokens != 3028005 or history.get("active_pair"):
            raise BudgetStop("historical_ledger_requires_recheck")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.locked() as state:
            state.setdefault("historical_tokens", self.historical_tokens)
            state.setdefault("historical_sha256", self.historical_hash)
            state.setdefault("study", "auditor-ablation")

    @contextlib.contextmanager
    def locked(self):
        if hashlib.sha256(self.historical_path.read_bytes()).hexdigest() != self.historical_hash:
            raise BudgetStop("historical_usage_changed_pause_for_reconciliation")
        with super().locked() as state:
            if state.get("historical_sha256", self.historical_hash) != self.historical_hash:
                raise BudgetStop("ablation_ancestry_mismatch")
            if self.historical_tokens + sum(c["charged_tokens"] for c in state["calls"]) > 6200000:
                raise BudgetStop("research_cumulative_authorization_exhausted")
            yield state

    def _run_ceiling(self, phase):
        return 25000 if phase == "smoke" else 100000 if phase == "pilot" else 10000

    def reserve(self, phase, run_id, ceiling, upper_tokens):
        # The parent performs atomic admission and conservative unknown settlement.
        # 3.15M + 3,028,005 is below the original 6.2M authorization.
        return super().reserve(phase, run_id, ceiling, upper_tokens)
