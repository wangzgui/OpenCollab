from __future__ import annotations

import dataclasses
import math
import time
from dataclasses import dataclass

from .contracts import Limits


class BudgetStop(RuntimeError):
    pass


@dataclass(frozen=True)
class Pricing:
    input_per_million: float
    output_per_million: float
    source: str
    currency: str = "USD"

    def __post_init__(self):
        if (
            any(
                isinstance(v, bool) or not math.isfinite(v) or v < 0
                for v in (self.input_per_million, self.output_per_million)
            )
            or not self.source
        ):
            raise ValueError("explicit nonnegative pricing and source required")

    @property
    def worst_rate(self):
        return max(self.input_per_million, self.output_per_million) / 1_000_000


class Budget:
    def __init__(self, limits: Limits, pricing: Pricing):
        self.limits, self.pricing = limits, pricing
        self.started = time.monotonic()
        self.execution_seconds = 0.0
        self.tokens = 0

    @property
    def token_ceiling(self):
        from decimal import Decimal

        maximum_rate = max(self.pricing.input_per_million, self.pricing.output_per_million)
        cost_ceiling = (
            int(Decimal(str(self.limits.max_cost)) * 1_000_000 / Decimal(str(maximum_rate)))
            if maximum_rate
            else self.limits.total_tokens
        )
        return min(self.limits.total_tokens, cost_ceiling)

    def remaining_seconds(self):
        return self.limits.wall_seconds - (time.monotonic() - self.started)

    def check_time(self):
        if self.remaining_seconds() <= 0:
            raise BudgetStop("wall_time_limit")

    def check(self, tokens=None):
        if tokens is not None:
            self.tokens = int(tokens)
        if self.remaining_seconds() <= 0:
            raise BudgetStop("wall_time_limit")
        if self.tokens >= self.token_ceiling:
            raise BudgetStop("token_or_cost_limit")

    def allowance(self, tokens, reserve=0):
        self.check(tokens)
        allowance = min(self.limits.stage_tokens, self.token_ceiling - self.tokens - reserve)
        if allowance < 256:
            raise BudgetStop("insufficient_stage_budget")
        return allowance

    def snapshot(self):
        return {
            "tokens": self.tokens,
            "token_ceiling": self.token_ceiling,
            "conservative_cost_upper_estimate": self.tokens * self.pricing.worst_rate,
            "pricing": dataclasses.asdict(self.pricing),
            "wall_seconds": time.monotonic() - self.started,
            "execution_seconds": self.execution_seconds,
            "note": (
                "Conservative estimate uses the larger input/output rate; not a provider invoice. "
                "Unreported usage cannot be reconciled here."
            ),
        }
