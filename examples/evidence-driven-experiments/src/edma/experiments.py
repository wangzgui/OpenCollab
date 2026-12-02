from __future__ import annotations

from collections import Counter


def analyze(history: list[dict], metric: str):
    accepted = [row for row in history if row["status"] == "accepted" and row.get("value") is not None]
    maximize = metric not in {"rmse", "mae", "log_loss"}
    best = (max if maximize else min)(accepted, key=lambda row: row["value"]) if accepted else None
    reference = accepted[0] if accepted else None
    comparisons = []
    for row in history:
        delta = (
            None
            if reference is None or row.get("value") is None
            else (row["value"] - reference["value"]) * (1 if maximize else -1)
        )
        comparisons.append(
            {
                "id": row["id"],
                "status": row["status"],
                "value": row.get("value"),
                "gain_over_first_accepted": delta,
                "seconds": row.get("seconds", 0),
                "failure": row.get("failure"),
                "recommendation": "retain"
                if best and row["id"] == best["id"]
                else "retain_for_evidence; do not promote",
            }
        )
    return {
        "best": best["id"] if best else None,
        "accepted": len(accepted),
        "failed": sum(row["status"] != "accepted" for row in history),
        "failure_counts": dict(Counter(row.get("failure") for row in history if row["status"] != "accepted")),
        "comparisons": comparisons,
        "interpretation": "Validation-only comparisons are exploratory; final holdout is evaluated after selection.",
    }
