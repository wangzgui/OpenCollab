"""Independent study admission, reusing durable provider settlement from V0.2."""

import contextlib
import contextvars

from ..budget import BudgetStop
from ..study_budget import StudyLedger


class EvaluationLedger(StudyLedger):
    def __init__(self, path, *, total=50000, compatibility_cap=50000):
        if type(total) is not int or not 50000 <= total <= 6200000:
            raise ValueError("EDMA-5 requires an explicit 50K..6.2M authorization")
        self.path = path
        if compatibility_cap not in {50000, 150000, 200000} or compatibility_cap > total:
            raise ValueError("unrecognized compatibility authorization")
        self.caps = {"smoke": compatibility_cap, "pilot": total - compatibility_cap}
        self.total_cap = total
        self._request = contextvars.ContextVar("edma5_admission", default=None)
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.locked() as state:
            if state.setdefault("study", "edma5") != "edma5" or state.setdefault("model", "glm-4.6v") != "glm-4.6v":
                raise BudgetStop("incorrect_model_or_study_ledger")
            state.setdefault("pairs", {})

    @contextlib.contextmanager
    def locked(self):
        with super().locked() as state:
            scope = self._request.get()
            if scope:
                phase, run_id = scope
                if phase == "pilot":
                    pair = state.get("active_pair") or {}
                    if not state.get("formal_approved") or run_id not in pair.get("runs", []):
                        raise BudgetStop("formal_pair_not_authorized")
                    if run_id in pair.get("finished", {}):
                        raise BudgetStop("formal_run_already_finished")
                elif state.get("active_pair"):
                    raise BudgetStop("compatibility_requests_forbidden_during_formal_pair")
            yield state

    def _run_ceiling(self, phase):
        return 50000 if phase == "smoke" else 200000

    def reserve(self, phase, run_id, ceiling, upper_tokens):
        token = self._request.set((phase, run_id))
        try:
            return super().reserve(phase, run_id, ceiling, upper_tokens)
        finally:
            self._request.reset(token)

    def start_pair(self, identity, runs, manifest):
        if len(runs) != 2 or len(set(runs)) != 2:
            raise ValueError("two independent run identities are required")
        with self.locked() as state:
            if not state.get("formal_approved") or state.get("manifest_sha256") != manifest:
                raise BudgetStop("formal_manifest_requires_user_approval")
            if state.get("active_pair") or identity in state["pairs"]:
                raise BudgetStop("pair_active_or_previously_started")
            calls = state["calls"]
            if any(c["status"] in {"pending", "unreconciled"} for c in calls):
                raise BudgetStop("unresolved_provider_usage")
            spent = sum(c["charged_tokens"] for c in calls)
            formal = sum(c["charged_tokens"] for c in calls if c["phase"] == "pilot")
            if spent + 400000 > self.total_cap or formal + 400000 > self.caps["pilot"]:
                raise BudgetStop("insufficient_budget_for_two_complete_200K_runs")
            pair = {"id": identity, "runs": list(runs), "finished": {}, "reserved_ceiling": 400000}
            state["pairs"][identity] = pair
            state["active_pair"] = pair

    def finish_run(self, run_id, status):
        with self.locked() as state:
            pair = state.get("active_pair") or {}
            if run_id not in pair.get("runs", []) or run_id in pair.get("finished", {}):
                raise ValueError("run is not an unfinished member of the active pair")
            pair["finished"][run_id] = status
            state["pairs"][pair["id"]] = pair
            if len(pair["finished"]) == 2:
                if any(c["status"] in {"pending", "unreconciled"} for c in state["calls"]):
                    raise BudgetStop("unresolved_provider_usage_requires_pause")
                state["active_pair"] = None
