"""Task-wise statistics and audit intervention evidence; no new model requests."""

import argparse
import csv
import datetime as dt
import json
from collections import Counter
from pathlib import Path

from auditor_ablation_analysis import stats, write
from edma.contracts import file_hash
from edma.memory import Repository


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def summarize(root, analysis):
    rows = json.loads((analysis / "results.json").read_text())
    protocol = json.loads((root / "protocol-frozen.json").read_text())
    ledger = json.loads((root / "ledger.json").read_text())
    calls = ledger["calls"]
    timing = []
    for row in rows:
        terminal = root / "runs" / row["run_id"] / "study-outcome.json"
        outcome = json.loads(terminal.read_text())
        start = dt.datetime.fromisoformat(outcome["started"]).timestamp()
        end = terminal.stat().st_mtime
        assert end >= start
        timing.append({"run_id": row["run_id"], "group": row["group"], "started": outcome["started"],
            "terminal_file_mtime_unix": end, "outer_elapsed_proxy_seconds": end - start,
            "terminal_sha256": file_hash(terminal),
            "definition": "Original once-written terminal JSON mtime minus started UTC; filesystem-clock proxy"})
    write(analysis / "outer-timing-observations.json", timing)
    groups = []
    for group in ("full", "no-audit"):
        selected = [r for r in rows if r["group"] == group]
        measured = [c for c in calls if c["phase"] == "pilot" and Path(c["run_id"]).name in {
            r["run_id"] for r in selected}]
        valid = sum(r.get("valid_experiments", 0) for r in selected)
        deterministic_valid = sum(r.get("deterministically_passed_experiments", 0) for r in selected)
        planned = sum(r.get("planned_experiments", 0) for r in selected)
        charged = sum(c["charged_tokens"] for c in measured)
        known = [c for c in measured if c.get("usage") is not None]
        unknown = [c for c in measured if c.get("usage") is None]
        wall = sum(r.get("wall_seconds", 0) for r in selected)
        groups.append({
            "group": group, "scheduled_runs": len(selected),
            "delivered": sum(r["task_success"] for r in selected),
            "task_success_rate": ratio(sum(r["task_success"] for r in selected), len(selected)),
            "valid_experiments": valid, "planned_experiments": planned,
            "deterministically_passed_experiments": deterministic_valid,
            "valid_completion_rate": ratio(valid, len(selected) * 3),
            "acceptance_rate": ratio(valid, planned),
            "completed_searches": sum(r.get("search_completed", False) for r in selected),
            "search_completion_rate": ratio(sum(r.get("search_completed", False) for r in selected), len(selected)),
            "reproduction_eligible": sum(r["task_success"] for r in selected),
            "reproduction_attempted": sum(r.get("reproduction") is not None for r in selected),
            "reproduction_passed": sum(r.get("reproduction") is True for r in selected),
            "charged_or_reserved_tokens": charged,
            "measured_tokens": sum(c["charged_tokens"] for c in known),
            "unknown_reserved_tokens": sum(c["charged_tokens"] for c in unknown),
            "unknown_calls": len(unknown), "model_calls": len(measured),
            "known_input_tokens": sum(c["usage"]["input_tokens"] for c in known),
            "known_output_tokens": sum(c["usage"]["output_tokens"] for c in known),
            "optional_usage_fields": {
                key: {"known_sum": sum(c["usage"][key] for c in known if c["usage"].get(key) is not None),
                      "observed_calls": sum(c["usage"].get(key) is not None for c in known),
                      "all_calls_known": all(c["usage"].get(key) is not None for c in known) and not unknown}
                for key in ("reasoning_tokens", "cache_read_tokens", "cache_creation_tokens")},
            "known_list_price_estimate_cny": sum(c.get("list_price_estimate_cny", 0) for c in known),
            "total_list_price_estimate_cny": None if unknown else sum(
                c.get("list_price_estimate_cny", 0) for c in known),
            "actual_package_consumption": None, "confirmed_cash_charge_cny": None,
            "wall_seconds": wall, "llm_seconds": sum(c.get("seconds", 0) for c in measured),
            "outer_elapsed_proxy_seconds": sum(t["outer_elapsed_proxy_seconds"] for t in timing if t["group"] == group),
            "training_seconds": sum(r.get("training_seconds") or 0 for r in selected),
            "execution_seconds": sum(r.get("execution_seconds", 0) for r in selected),
            "tokens_per_valid_experiment": ratio(charged, valid),
            "tokens_per_deterministically_passed_experiment": ratio(charged, deterministic_valid),
            "seconds_per_valid_experiment": ratio(wall, valid),
            "auditor_tokens": sum(c["charged_tokens"] for c in measured if c.get("stage") == "auditor"),
            "auditor_calls": sum(c.get("stage") == "auditor" for c in measured),
            "auditor_llm_seconds": sum(c.get("seconds", 0) for c in measured if c.get("stage") == "auditor"),
            "failures": dict(sum((Counter(r.get("failure_types", {})) for r in selected), Counter())),
            "stop_reasons": dict(Counter(r.get("stop_reason", "not_started") for r in selected)),
            "code_repairs": sum(r.get("code_repairs", 0) for r in selected),
            "evidence_repairs": sum(r.get("evidence_repairs", 0) for r in selected),
            "metric_aggregation": "Task-specific metrics are never averaged across tasks",
        })
    write(analysis / "summary_by_organization.json", groups)
    columns = list(groups[0])
    with (analysis / "summary_by_organization.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in g.items()} for g in groups)
    comparisons = []
    for task, frozen in protocol["tasks"].items():
        pairings = []
        direction = -1 if frozen["configuration"]["metric"] in {"mae", "rmse", "log_loss"} else 1
        for repeat in (1, 2, 3):
            pair = {r["group"]: r for r in rows if r["task"] == task and r["repeat"] == repeat}
            a, b = pair["full"].get("final_holdout"), pair["no-audit"].get("final_holdout")
            delta = direction * (a - b) if a is not None and b is not None else None
            winner = None if delta is None else "tie" if abs(delta) <= 1e-12 else "full" if delta > 0 else "no-audit"
            pairings.append({"repeat": repeat, "direction_adjusted_full_minus_no_audit": delta, "winner": winner})
        means = {g: stats([r.get("final_holdout") for r in rows if r["task"] == task and r["group"] == g])
                 for g in ("full", "no-audit")}
        delta = direction * (means["full"]["mean"] - means["no-audit"]["mean"]) if all(
            v["mean"] is not None for v in means.values()) else None
        comparisons.append({"task": task, "metric": frozen["configuration"]["metric"],
            "holdout": means, "direction_adjusted_mean_full_minus_no_audit": delta, "paired": pairings,
            "missing_prediction_policy": "No imputation; valid n reported; conditional on available predictions"})
    write(analysis / "task_comparisons.json", comparisons)

    interventions, repeats = [], []
    for cell in protocol["runs"]:
        folder = root / "runs" / cell["run_id"]
        if not (folder / "registry.json").exists() or not (folder / "summary.json").exists():
            continue
        repo = Repository(folder, create=False)
        events = repo.history()
        summary = json.loads((folder / "summary.json").read_text())
        for exp in summary["experiments"]:
            fingerprints = {}
            for attempt in exp["attempts"]:
                prefix = attempt["code"].removesuffix(".code.py") if attempt.get("code") else None
                validation = repo.read_json(attempt["validation"]) if attempt.get("validation") else {}
                audit = repo.read_json(attempt["audit"]) if attempt.get("audit") else {}
                if audit and audit.get("origin") == "llm":
                    citations = [i for f in audit.get("findings", []) for i in f.get("evidence", [])]
                    interventions.append({
                        **cell, "experiment": exp["id"], "attempt": attempt["attempt"],
                        "audit_reference": attempt["audit"], "audit": audit,
                        "validator_passed": validation.get("passed"),
                        "citations_all_exist": all(i in repo.registry for i in citations) if citations else None,
                        "finding_count": len(audit.get("findings", [])),
                        "problem_finding_count": len(audit.get("findings", [])) if audit["verdict"] != "PASS" else 0,
                        "experiment_eventually_accepted": exp["status"] == "accepted",
                        "later_attempts": sum(a["attempt"] > attempt["attempt"] for a in exp["attempts"]),
                        "events": [e for e in events if e.get("experiment") == exp["id"] and e["type"] in {
                            "recovery", "audit_disposition"}],
                        "independent_adjudication": "unresolved until evidence-based review; not ground truth",
                    })
                if prefix and validation.get("passed") and prefix + ".execution.json" in repo.registry:
                    fingerprint = file_hash(repo.resolve(attempt["code"]))
                    if fingerprint in fingerprints:
                        previous_prefix = f"{exp['id']}.a{fingerprints[fingerprint]}"
                        identical_inputs = repo.read_json(previous_prefix + ".runner.json")["input_hashes"] == (
                            repo.read_json(prefix + ".runner.json")["input_hashes"])
                        executions = [repo.read_json(i) for i in repo.registry
                                      if i.startswith(prefix + ".") and i.endswith(".execution.json")]
                        runners = [repo.read_json(i) for i in repo.registry
                                   if i.startswith(prefix + ".") and i.endswith(".runner.json")]
                        repeats.append({**cell, "experiment": exp["id"],
                            "prior_attempt": fingerprints[fingerprint], "repeated_attempt": attempt["attempt"],
                            "source_sha256": fingerprint, "card_fixed_within_experiment": True,
                            "identical_runner_input_hashes": identical_inputs,
                            "repeated_fit_seconds": sum(e.get("resources", {}).get("pipeline_fit_seconds", 0)
                                                        for e in executions),
                            "repeated_runner_seconds": sum(e.get("seconds", 0) for e in runners),
                            "definition": "same code/card re-executed after passed Validator; unnecessary-work proxy"})
                    fingerprints[fingerprint] = attempt["attempt"]
    write(analysis / "audit-interventions.json", interventions)
    write(analysis / "retraining-forensics.json", repeats)
    phase = {}
    for name in ("smoke", "pilot", "review"):
        selected = [c for c in calls if c["phase"] == name]
        phase[name] = {"calls": len(selected), "charged_or_reserved_tokens": sum(c["charged_tokens"] for c in selected),
            "measured_tokens": sum(c["charged_tokens"] for c in selected if c.get("usage") is not None),
            "unknown_reserved_tokens": sum(c["charged_tokens"] for c in selected if c.get("usage") is None)}
    write(analysis / "resource-ledger-summary.json", {
        "phase": phase, "incremental_authorization": 3150000, "historical_accounted": 3028005,
        "historical_unknown": 33880, "new_accounted": sum(c["charged_tokens"] for c in calls),
        "cumulative_accounted": 3028005 + sum(c["charged_tokens"] for c in calls),
        "cash_invoice": None, "resource_package_actual_deduction": None,
        "list_price_source": "https://docs.bigmodel.cn/cn/guide/start/pricing",
        "prices_verified": "2026-12-04; GLM-4.6V <32K: 1/3/0.2 CNY per million input/output/cache; >=32K: 2/6/0.4",
    })
    mapping = json.loads((analysis / "blinding-map.json").read_text())
    review_rows = []
    for path in sorted((analysis / "semantic-review").glob("*/assessment.json")):
        observed = json.loads(path.read_text())
        run_id = mapping[path.parent.name]
        cell = next(r for r in rows if r["run_id"] == run_id)
        review_rows.append({"case": path.parent.name, "run_id": run_id, "group": cell["group"],
            "submission_accepted": observed["submission_accepted"],
            "workflow_status": observed["status"], "agent_result": observed.get("agent_result"),
            "assessment": observed["assessment"], "calls": len(observed["usage"]["calls"]),
            "tokens": observed["usage"]["charged_or_reserved_tokens"], "ground_truth": False})
    write(analysis / "posthoc-review-results.json", review_rows)
    write(analysis / "posthoc-review-summary.json", {
        "deterministic_packets": len(list((analysis / "blinded-packets").glob("C*.json"))),
        "semantic_attempts": len(review_rows),
        "valid_submissions": sum(r["submission_accepted"] for r in review_rows),
        "no_model_call_cases": sum(r["calls"] == 0 for r in review_rows),
        "native_workflow_completion_is_not_valid_assessment": True,
        "by_group": {g: {"scheduled": 15, "valid_submissions": sum(
            r["submission_accepted"] for r in review_rows if r["group"] == g)} for g in ("full", "no-audit")},
        "missing_reasons": dict(Counter((r["agent_result"] or {}).get("reason", "unknown")
                                        for r in review_rows if not r["submission_accepted"])),
        "defect_escape_rate": None, "precision_recall": None,
        "limit": "Unequal semantic-review coverage cannot support group scientific error-rate comparison",
    })
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--analysis", type=Path, required=True)
    args = parser.parse_args()
    summarize(args.root, args.analysis)
