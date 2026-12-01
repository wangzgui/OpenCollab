"""Compare two independent real-model pilot repositories without making causal claims."""

import json
from collections import Counter
from pathlib import Path

from .memory import Repository


def summarize(root):
    repo = Repository(Path(root), create=False)
    repo.verify_all()
    report = json.loads((repo.root / "summary.json").read_text(encoding="utf-8"))
    config = repo.read_json("run-configuration.json")
    usage_id = "provider-usage-final.json" if "provider-usage-final.json" in repo.registry else "provider-usage.json"
    calls = repo.read_json(usage_id)["calls"]
    if not calls:
        raise ValueError("no actual provider calls recorded; cannot produce a real-model pilot comparison")
    known = [c for c in calls if "usage" in c]

    def total(name):
        values = [c["usage"].get(name) for c in known]
        return sum(values) if len(known) == len(calls) and all(v is not None for v in values) else None

    fit = {"search": [], "final": []}
    for identity in repo.registry:
        if identity.endswith(".execution.json"):
            record = repo.read_json(identity)
            if "resources" in record and "pipeline_fit_seconds" in record["resources"]:
                fit["final" if identity.startswith("final-") else "search"].append(
                    record["resources"]["pipeline_fit_seconds"]
                )
    history = report["experiments"]
    accepted = [e for e in history if e["status"] == "accepted"]
    events = repo.history()
    final = report.get("final") or {}
    by_stage = {}
    for call in calls:
        stage = call.get("stage", "unknown")
        item = by_stage.setdefault(stage, {"model_calls": 0, "charged_or_reserved_tokens": 0})
        item["model_calls"] += 1
        item["charged_or_reserved_tokens"] += call["charged_tokens"]
    summary = {
        "mode": report["task"]["mode"],
        "application_success": report["application_success"],
        "valid_experiments": len(accepted),
        "planned_experiments": len(history),
        "best_validation_accuracy": max((e["value"] for e in accepted), default=None),
        "final_holdout_accuracy": final.get("holdout", {}).get("value"),
        "external_prediction_success": report["external_prediction_success"],
        "submission_success": report["submission_success"],
        "input_tokens": total("input_tokens"),
        "output_tokens": total("output_tokens"),
        "reasoning_tokens": total("reasoning_tokens"),
        "cache_read_tokens": total("cache_read_tokens"),
        "cache_creation_tokens": total("cache_creation_tokens"),
        "charged_or_reserved_tokens": sum(c["charged_tokens"] for c in calls),
        "model_calls": len(calls),
        "list_price_estimate_cny": sum(c["list_price_estimate_cny"] for c in known)
        if len(known) == len(calls) and all(c.get("list_price_estimate_cny") is not None for c in known)
        else None,
        "actual_package_consumption": None,
        "confirmed_cash_charge_cny": None,
        "unreconciled_calls": sum(c["status"] != "settled" for c in calls),
        "wall_seconds": report["budget"]["wall_seconds"],
        "pipeline_fit_seconds": {key: sum(values) if values else None for key, values in fit.items()},
        "fit_time_scope": "Observed completed-worker measurements; failed/incomplete training time may be unknown",
        "execution_seconds": report["budget"]["execution_seconds"],
        "repair_attempts": sum(max(0, len(e["attempts"]) - 1) for e in history),
        "audit_rejections": sum(e["type"] == "audit_completed" and e["verdict"] != "PASS" for e in events),
        "llm_audit_rejections": sum(
            e["type"] == "audit_completed" and e.get("origin", "llm") == "llm" and e["verdict"] != "PASS"
            for e in events
        ),
        "controller_rejections": sum(
            e["type"] == "audit_completed" and e.get("origin") == "controller_deterministic" for e in events
        ),
        "llm_audit_skips": sum(e["type"] == "llm_audit_skipped" for e in events),
        "repair_submissions": sum(bool(a.get("code")) for e in history for a in e["attempts"][1:]),
        "successful_repair_experiments": sum(e["status"] == "accepted" and len(e["attempts"]) > 1 for e in history),
        "plan_rejections": sum(e["type"] == "plan_rejected" for e in events),
        "failures": dict(Counter(e.get("failure") or e["status"] for e in history if e["status"] != "accepted")),
        "usage_by_stage": by_stage,
        "stop_reason": report["stop_reason"],
        "provider_models": sorted({c["provider_model"] for c in calls if c.get("provider_model")}),
        "reproduction": "not run",
    }
    reproductions = list(repo.root.glob("reproduction*/artifacts/reproduction.json"))
    if reproductions:
        summary["reproduction"] = [json.loads(p.read_text(encoding="utf-8")) for p in reproductions]
    protocol = json.loads((repo.root / "private-data/protocol.json").read_text(encoding="utf-8"))
    return summary, config, protocol["id"]


def compare(single, multi, output):
    single, multi, output = Path(single).resolve(), Path(multi).resolve(), Path(output).resolve()
    if single == multi or output.exists():
        raise ValueError("independent runs and a new output directory are required")
    a, ac, split_a = summarize(single)
    b, bc, split_b = summarize(multi)
    if a["mode"] != "single" or b["mode"] != "multi":
        raise ValueError("pass Single followed by Multi")
    fields = ("provider", "source_sha256", "controller_versions", "image_id", "data_sha256", "pilot_manifest_sha256")
    if split_a != split_b or any(ac.get(k) != bc.get(k) for k in fields) or not ac.get("pilot_manifest_sha256"):
        raise ValueError("pilot controls differ or were not frozen")
    record = {
        "type": "pilot_n1_per_group",
        "controls_matched": True,
        "single": a,
        "multi": b,
        "limitations": [
            "One task, one run per group; no statistical significance or generalization claim",
            "Finished public competition may appear in pretraining data; contamination cannot be ruled out",
            "Session history, tool permissions and stage caps differ; not an isolated agent-count effect",
            "Provider model alias is not an immutable serving-revision identifier",
            "List-price estimates are not package deductions or cash invoices; null means unconfirmed",
        ],
    }
    output.mkdir(parents=True)
    (output / "comparison.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    rows = ["# Exploratory pilot comparison", "", "| Metric | Single | Multi |", "|---|---:|---:|"]
    for key in a:
        rows.append(f"| {key} | {json.dumps(a[key])} | {json.dumps(b[key])} |")
    rows += ["", "## Limitations", "", *["- " + v for v in record["limitations"]]]
    (output / "comparison.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return record
