"""Prespecified external metrics. This code is never available as an Agent tool."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import metrics

from ..contracts import file_hash
from ..data import ROW, TARGET
from ..experiments import analyze
from ..memory import Repository


def extract_run(root, cell, reference=None):
    root = Path(root)
    repo = Repository(root, create=False)
    repo.verify_all()
    report = json.loads((root / "summary.json").read_text())
    config = repo.read_json("run-configuration.json")
    calls = repo.read_json("provider-usage-final.json")["calls"]
    events = repo.history()
    history = report["experiments"]
    accepted = [r for r in history if r["status"] == "accepted"]
    best_id = analyze(history, report["task"]["metric"])["best"]
    best = next((r for r in accepted if r["id"] == best_id), None)
    holdout = (report.get("final") or {}).get("holdout") or {}
    direction = -1 if report["task"]["metric"] in {"mae", "rmse", "log_loss"} else 1

    def usage_total(key):
        values = [c.get("usage", {}).get(key) for c in calls]
        return sum(values) if values and all(v is not None for v in values) else None

    def ratio(a, b):
        return a / b if b else None

    failures = Counter(e.get("failure_type") for e in events if e["type"] == "failure")
    for event in events:
        if event["type"] == "audit_disposition" and event.get("failure_type") in {
            "evidence",
            "scientific",
            "disagreement",
        }:
            failures[event["failure_type"]] += 1
        elif event["type"] == "infrastructure_stop":
            failures["infrastructure"] += 1
    recovery = [e for e in events if e["type"] == "recovery"]
    code_repairs = [e for e in recovery if e.get("action") == "code_repair"]
    evidence_repairs = [e for e in recovery if e.get("action") == "evidence_repair"]
    repaired = {e["experiment"] for e in recovery}
    recovered = {r["id"] for r in accepted} & repaired
    tokens = sum(c["charged_tokens"] for c in calls)
    wall = report["budget"]["wall_seconds"]
    stop = report["stop_reason"]
    validations = [repo.read_json(i) for i in repo.registry if i.endswith(".validation.json") and i.startswith("e")]
    execution = [repo.read_json(i) for i in repo.registry if i.endswith(".execution.json")]
    training = [v["resources"]["pipeline_fit_seconds"] for v in execution if "resources" in v]
    protocol = json.loads((root / "private-data/protocol.json").read_text())
    budget_failure = "budget" in stop.lower() or "token" in stop.lower() or "reservation" in stop.lower()
    if budget_failure:
        failures["budget_exhaustion"] += 1
    record = {
        **cell,
        "status": "finished",
        "frozen_version": config.get("frozen_version"),
        "source_sha256": config["source_sha256"],
        "model": config["provider"]["model"],
        "data_hash": config["data_sha256"],
        "split_hash": protocol["id"],
        "valid_experiments": len(accepted),
        "planned_experiments": len(history),
        "valid_experiment_completion_rate": len(accepted) / 3,
        "experiment_acceptance_rate": ratio(len(accepted), len(history)),
        "search_completed": len(history) == 3 and all(r["status"] in {"accepted", "failed"} for r in history),
        "final_delivery": bool(report["application_success"]),
        "protocol_compliance": protocol["id"] == config.get("expected_split_sha256", protocol["id"])
        and all(v["checks"].get("split_disjoint", False) for v in validations if v["passed"]),
        "best_validation": best["value"] if best else None,
        "final_holdout": holdout.get("value") if best and holdout.get("passed") else None,
        "generalization_gap": direction * (best["value"] - holdout["value"])
        if best and holdout.get("passed")
        else None,
        "fold_values": best["attempts"][-1] and repo.read_json(best["attempts"][-1]["validation"]).get("fold_values")
        if best
        else None,
        "baseline_improvement": direction * (holdout["value"] - reference["holdout"])
        if best and holdout.get("passed") and reference and reference.get("holdout") is not None
        else None,
        "experiment_path": [{k: r.get(k) for k in ("id", "status", "value", "failure")} for r in history],
        "experiment_cards": [r["card"] for r in history],
        "gain_over_first_accepted": [
            {"experiment": r["id"], "gain": direction * (r["value"] - accepted[0]["value"])} for r in accepted
        ],
        "input_tokens": usage_total("input_tokens"),
        "output_tokens": usage_total("output_tokens"),
        "reasoning_tokens": usage_total("reasoning_tokens"),
        "cache_read_tokens": usage_total("cache_read_tokens"),
        "cache_creation_tokens": usage_total("cache_creation_tokens"),
        "charged_or_reserved_tokens": tokens,
        "model_calls": len(calls),
        "unknown_usage_calls": sum(c["status"] != "settled" for c in calls),
        "mean_input_tokens": float(np.mean([c["usage"]["input_tokens"] for c in calls if "usage" in c]))
        if any("usage" in c for c in calls)
        else None,
        "max_input_tokens": max((c["usage"]["input_tokens"] for c in calls if "usage" in c), default=None),
        "wall_seconds": wall,
        "llm_seconds": sum(c.get("seconds", 0) for c in calls),
        "training_seconds": sum(training) if training else None,
        "execution_seconds": report["budget"]["execution_seconds"],
        "max_worker_rss_kb": max((v["resources"]["max_rss_kb"] for v in execution if "resources" in v), default=None),
        "list_price_estimate_cny": sum(c["list_price_estimate_cny"] for c in calls)
        if calls and all(c.get("list_price_estimate_cny") is not None for c in calls)
        else None,
        "actual_package_consumption": None,
        "confirmed_cash_charge_cny": None,
        "tokens_per_valid_experiment": ratio(tokens, len(accepted)),
        "seconds_per_valid_experiment": ratio(wall, len(accepted)),
        "failure_types": dict(failures),
        "code_repairs": len(code_repairs),
        "evidence_repairs": len(evidence_repairs),
        "recovery_success_rate": ratio(len(recovered), len(repaired)),
        "recovery_denominator": "distinct experiments receiving a recorded recovery",
        "duplicate_proposals": sum(e["type"] == "plan_rejected" and "duplicate" in e.get("reason", "") for e in events),
        "proposal_attempts": len(history) + sum(e["type"] == "plan_rejected" for e in events),
        "premature_termination": len(history) < 3,
        "budget_related_failure": budget_failure,
        "history_utilization": sum(
            bool(r["card"].get("parents")) or r["card"]["source"].startswith("e0") for r in history
        ),
        "plan_execution_consistency": ratio(
            sum(v["checks"].get("declared_configuration", False) for v in validations), len(validations)
        ),
        "handoff_success_rate": ratio(sum(v["passed"] for v in validations), len(validations))
        if cell["mode"] == "multi"
        else None,
        "handoff_definition": "verified attempts / submitted attempts; deterministic contract handoff proxy",
        "audit_decisions": [e for e in events if e["type"] == "audit_completed"],
        "context_shaping": [e for e in events if e.get("event_type") == "context_shaping"],
        "role_usage": {},
        "auxiliary_metrics": {},
        "stop_reason": stop,
        "scientific_detection_accuracy": None,
        "scientific_detection_note": "No authored ground truth in main tasks",
        "artifact_root": str(root),
        "reproduction": None,
    }
    for c in calls:
        group = record["role_usage"].setdefault(c.get("stage", "unknown"), {"calls": 0, "tokens": 0})
        group["calls"] += 1
        group["tokens"] += c["charged_tokens"]
    if best and holdout.get("passed"):
        prediction = pd.read_csv(repo.resolve("final-holdout.predictions.csv"))
        labels = pd.read_csv(root / "private-data/labels.csv").set_index(ROW)[TARGET]
        assert prediction[ROW].tolist() == protocol["holdout"]
        y = labels.loc[prediction[ROW]].to_numpy()
        pred = prediction.prediction.to_numpy()
        if report["task"]["kind"] == "regression":
            auxiliary = {
                "rmse": float(np.sqrt(metrics.mean_squared_error(y, pred))),
                "r2": float(metrics.r2_score(y, pred)),
            }
        else:
            auxiliary = {
                "macro_f1": float(metrics.f1_score(y, pred, average="macro", zero_division=0)),
                "per_class_recall": metrics.recall_score(y, pred, average=None, zero_division=0).tolist(),
            }
            if cell["task"] == "T3":
                auxiliary.update(
                    average_precision=float(metrics.average_precision_score(y, prediction.probability_1)),
                    minority_recall=float(metrics.recall_score(y, pred, zero_division=0)),
                    balanced_accuracy=float(metrics.balanced_accuracy_score(y, pred)),
                    threshold_policy="native predicted labels; no holdout threshold selection",
                )
        if cell["task"] in {"T4", "T5"}:
            raw = pd.read_csv(report["task"].get("csv", "")) if "csv" in report["task"] else None
            # Source CSV is intentionally absent from public task records; use frozen metadata instead.
            if raw is None:
                input_path = Path(config["benchmark_input_csv"])
                if file_hash(input_path) != config["data_sha256"]:
                    raise ValueError("frozen input changed before subgroup evaluation")
                raw = pd.read_csv(input_path)
            key = "subject#" if cell["task"] == "T4" else "hour"
            groups = raw.iloc[prediction[ROW]][key].to_numpy()
            auxiliary["holdout_subgroup_mae"] = {
                str(g): {
                    "n": int((groups == g).sum()),
                    "mae": float(np.mean(np.abs(y[groups == g] - pred[groups == g]))),
                }
                for g in np.unique(groups)
            }
        record["auxiliary_metrics"] = auxiliary
    reproductions = list(root.glob("reproduction*/artifacts/reproduction.json"))
    if reproductions:
        record["reproduction"] = all(json.loads(p.read_text())["metric_matches"] for p in reproductions)
    audits = [repo.read_json(i) for i in repo.registry if i.endswith(".audit.json")]
    citations = [identity for a in audits for finding in a.get("findings", []) for identity in finding["evidence"]]
    record["citation_correctness"] = ratio(sum(i in repo.registry for i in citations), len(citations))
    record["citation_count"] = len(citations)
    record["evidence_coverage"] = ratio(
        sum(
            all(key in a.get("reviewed_artifacts", {}) for key in ("code", "validation", "execution", "runner"))
            for a in audits
            if a["verdict"] == "PASS"
        ),
        sum(a["verdict"] == "PASS" for a in audits),
    )
    record["unsupported_claim_rate"] = None
    record["unsupported_claim_note"] = "Requires evidence-grounded human case coding; no automated truth claimed"
    record["duplicate_proposal_rate"] = ratio(record["duplicate_proposals"], record["proposal_attempts"])
    record["unnecessary_retraining"] = 0
    evidence_windows = set()
    for event in events:
        if event["type"] == "recovery" and event.get("action") == "evidence_repair":
            evidence_windows.add(event["experiment"])
        elif event["type"] == "experiment_executed" and event.get("experiment") in evidence_windows:
            record["unnecessary_retraining"] += 1
        elif event["type"] == "audit_completed":
            evidence_windows.discard(event.get("experiment"))
    payloads = {}
    for path in (root / "opencollab").glob("[0-9]*.json"):
        for message in json.loads(path.read_text()).get("messages", []):
            if message.get("role") == "tool":
                payloads[message.get("tool_call_id")] = str(message.get("content", ""))
    total_chars = sum(map(len, payloads.values()))
    unique_chars = sum(map(len, set(payloads.values())))
    record["exact_duplicate_tool_result_character_fraction"] = ratio(total_chars - unique_chars, total_chars)
    record["redundancy_proxy_definition"] = (
        "Exact repeated tool-result characters across distinct tool-call IDs in saved histories; not semantic tokens"
    )
    record["request_character_totals_by_role"] = {
        role: sum(c.get("context_characters", {}).get(role, 0) for c in calls)
        for role in ("system", "user", "assistant", "tool")
    }
    adapter_required = cell["task"] in {"T3", "T5"}
    adapter = (
        repo.read_json("benchmark-external.validation.json")
        if "benchmark-external.validation.json" in repo.registry
        else {}
    )
    record["external_adapter"] = adapter if adapter_required else None
    record["final_delivery"] = record["final_delivery"] and (not adapter_required or adapter.get("passed", False))
    record["task_success"] = record["final_delivery"] and record["protocol_compliance"]
    return record


def aggregate(manifest_path, run_root, destination, reference_path=None):
    manifest = json.loads(Path(manifest_path).read_text())
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    references = json.loads(Path(reference_path).read_text()) if reference_path else {}
    rows = []
    for cell in manifest["runs"]:
        root = Path(run_root) / cell["run_id"]
        if (root / "summary.json").exists():
            rows.append(extract_run(root, cell, references.get(cell["task"], {}).get("linear")))
        else:
            rows.append({**cell, "status": "not_run", "reason": "no completed run repository"})
    (destination / "results.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    keys = sorted(set().union(*(row.keys() for row in rows)))
    with (destination / "results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in r.items()} for r in rows)
    summaries = []
    for task in sorted(manifest["tasks"]):
        for mode in ("single", "multi"):
            actual = [r for r in rows if r["task"] == task and r["mode"] == mode and r["status"] == "finished"]
            summary = {
                "task": task,
                "mode": mode,
                "scheduled": 3,
                "observed": len(actual),
                "successes": sum(r["task_success"] for r in actual),
                "failures": sum(not r["task_success"] for r in actual),
                "metrics": {},
            }
            summary["task_success_rate"] = summary["successes"] / len(actual) if actual else None
            summary["final_delivery_rate"] = sum(r["final_delivery"] for r in actual) / len(actual) if actual else None
            summary["search_completion_rate"] = (
                sum(r["search_completed"] for r in actual) / len(actual) if actual else None
            )
            eligible = sum(r["final_holdout"] is not None for r in actual)
            observed_reproduction = [r["reproduction"] for r in actual if r["reproduction"] is not None]
            summary["reproduction_eligible"] = eligible
            summary["reproduction_attempted"] = len(observed_reproduction)
            summary["reproduction_rate"] = (
                sum(observed_reproduction) / eligible if eligible and len(observed_reproduction) == eligible else None
            )
            for metric in (
                "final_holdout",
                "best_validation",
                "valid_experiment_completion_rate",
                "charged_or_reserved_tokens",
                "wall_seconds",
                "training_seconds",
            ):
                values = [r[metric] for r in actual if r.get(metric) is not None]
                summary["metrics"][metric] = {
                    "n": len(values),
                    "mean": float(np.mean(values)) if values else None,
                    "std": float(np.std(values, ddof=1)) if len(values) > 1 else None,
                    "median": float(np.median(values)) if values else None,
                    "min": min(values) if values else None,
                    "max": max(values) if values else None,
                }
            summaries.append(summary)
    (destination / "summary_by_task.json").write_text(json.dumps(summaries, indent=2))
    with (destination / "summary_by_task.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows({**r, "metrics": json.dumps(r["metrics"])} for r in summaries)
    actual = [r for r in rows if r["status"] == "finished"]
    organization = []
    for mode in ("single", "multi"):
        group = [r for r in actual if r["mode"] == mode]
        valid = sum(r["valid_experiments"] for r in group)
        organization.append(
            {
                "mode": mode,
                "observed_runs": len(group),
                "scheduled_runs": 15,
                "covered_tasks": sum(r["mode"] == mode and r["observed"] > 0 for r in summaries),
                "macro_task_success_rate": float(
                    np.mean([r["task_success_rate"] for r in summaries if r["mode"] == mode and r["observed"] > 0])
                )
                if group
                else None,
                "observed_task_success_rate": sum(r["task_success"] for r in group) / len(group) if group else None,
                "scheduled_coverage": len(group) / 15,
                "valid_experiments": valid,
                "charged_or_reserved_tokens": sum(r["charged_or_reserved_tokens"] for r in group),
                "wall_seconds": sum(r["wall_seconds"] for r in group),
                "tokens_per_valid_experiment": sum(r["charged_or_reserved_tokens"] for r in group) / valid
                if valid
                else None,
                "predictive_scores_not_pooled_across_tasks": True,
            }
        )
    with (destination / "summary_by_organization.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(organization[0]))
        writer.writeheader()
        writer.writerows(organization)
    failures = Counter()
    for r in actual:
        failures.update(r["failure_types"])
    (destination / "failure_analysis.json").write_text(json.dumps(dict(failures), indent=2))
    (destination / "resource_analysis.json").write_text(json.dumps(organization, indent=2))
    (destination / "run_manifest.json").write_text(json.dumps(manifest, indent=2))
    comparisons, pareto = [], []
    for task in manifest["tasks"]:
        group = [r for r in actual if r["task"] == task]
        direction = -1 if manifest["tasks"][task]["configuration"]["metric"] in {"mae", "rmse", "log_loss"} else 1
        means = {
            m: [r["final_holdout"] for r in group if r["mode"] == m and r["final_holdout"] is not None]
            for m in ("single", "multi")
        }
        delta = (
            direction * (float(np.mean(means["multi"])) - float(np.mean(means["single"])))
            if all(means.values())
            else None
        )
        comparisons.append(
            {
                "task": task,
                "single_n": len(means["single"]),
                "multi_n": len(means["multi"]),
                "direction_adjusted_multi_minus_single": delta,
                "winner": None
                if delta is None
                else "tie"
                if abs(delta) <= 1e-12
                else "multi"
                if delta > 0
                else "single",
            }
        )
        eligible = [r for r in group if r["task_success"] and r["final_holdout"] is not None]
        for row in eligible:

            def dominates(other):
                pairs = [
                    (direction * other["final_holdout"], direction * row["final_holdout"]),
                    (-other["charged_or_reserved_tokens"], -row["charged_or_reserved_tokens"]),
                    (-other["wall_seconds"], -row["wall_seconds"]),
                ]
                return all(a >= b for a, b in pairs) and any(a > b for a, b in pairs)

            pareto.append(
                {
                    "task": task,
                    "run_id": row["run_id"],
                    "on_frontier": not any(dominates(other) for other in eligible),
                    "valid_experiments": row["valid_experiments"],
                }
            )
        text = [f"# {task} case evidence", "", "No causal or significance inference from this small sample.", ""]
        for row in group:
            text += [
                f"## {row['run_id']}",
                "",
                f"Stop: {row['stop_reason']}",
                "",
                "```json",
                json.dumps(
                    {
                        k: row[k]
                        for k in (
                            "experiment_path",
                            "failure_types",
                            "role_usage",
                            "audit_decisions",
                            "auxiliary_metrics",
                        )
                    },
                    indent=2,
                ),
                "```",
                "",
            ]
        (destination / f"{task}-case-evidence.md").write_text("\n".join(text))
    (destination / "task_comparisons.json").write_text(json.dumps(comparisons, indent=2))
    (destination / "pareto.json").write_text(json.dumps(pareto, indent=2))
    return {"scheduled": len(rows), "observed": len(actual), "not_run": len(rows) - len(actual)}
