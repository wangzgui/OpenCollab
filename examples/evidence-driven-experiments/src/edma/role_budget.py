"""Non-transferable role envelopes for explicitly configured ablation studies."""

from .budget import BudgetStop


class RoleBudget:
    def __init__(self, total, audit_tokens=0):
        if type(audit_tokens) is not int or not 0 <= audit_tokens < total:
            raise ValueError("audit pool must be a nonnegative integer below the run ceiling")
        self.enabled = audit_tokens > 0
        self.caps = {"research": total - audit_tokens, "audit": audit_tokens}
        self.used = {"research": 0, "audit": 0}
        self.role = None
        self.accounted = 0

    def settle(self, cumulative):
        if cumulative < self.accounted:
            raise ValueError("native cumulative usage cannot decrease")
        delta = cumulative - self.accounted
        if self.role is not None:
            self.used["audit" if self.role == "auditor" else "research"] += delta
        elif delta:
            raise ValueError("unattributed role usage")
        self.accounted = cumulative

    def select(self, role, cumulative):
        self.settle(cumulative)
        self.role = role

    def allowance(self, ordinary, cumulative):
        self.settle(cumulative)
        if not self.enabled:
            return ordinary
        pool = "audit" if self.role == "auditor" else "research"
        grant = min(ordinary, self.caps[pool] - self.used[pool])
        if grant < 256:
            raise BudgetStop(f"{pool}_role_pool_exhausted")
        return grant

    def snapshot(self):
        return {"enabled": self.enabled, "caps": dict(self.caps), "used": dict(self.used),
                "unspent_audit_not_transferable": max(0, self.caps["audit"] - self.used["audit"])}
