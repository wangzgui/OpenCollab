"""Offline A/B/C sensitivity analysis; never alters original run records."""

import argparse
import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from edma.contracts import file_hash
from edma.evaluation.metrics import extract_run
from edma.memory import Repository

METRICS = (
    "final_holdout",
    "best_validation",
    "generalization_gap",
    "valid_experiment_completion_rate",
    "experiment_acceptance_rate",
    "charged_or_reserved_tokens",
    "wall_seconds",
    "training_seconds",
    "execution_seconds",
    "llm_seconds",
    "tokens_per_valid_experiment",
    "seconds_per_valid_experiment",
    "input_tokens",
    "output_tokens",
    "mean_input_tokens",
    "max_input_tokens",
    "citation_correctness",
    "evidence_coverage",
    "handoff_success_rate",
    "plan_execution_consistency",
    "exact_duplicate_tool_result_character_fraction",
)


def stats(values):
    values = [v for v in values if isinstance(v, (int, float)) and math.isfinite(v)]
    return {
        "n": len(values),
        "mean": statistics.mean(values) if values else None,
        "std": statistics.stdev(values) if len(values) > 1 else None,
        "median": statistics.median(values) if values else None,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
    }


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def compose_views(original, replacement, startup):
    assert len(original) == 30 and len(replacement) == 3 and len(startup) == 3
    assert len({r["run_id"] for r in original + replacement + startup}) == 36
    mapping = {r["original_run_id"]: r for r in replacement}
    assert set(mapping) == {"T4-r1-multi", "T5-r1-single", "T5-r1-multi"}
    assert all(not r["task_success"] for r in original if r["run_id"] in mapping)
    for old in original:
        if old["run_id"] in mapping:
            new = mapping[old["run_id"]]
            assert all(old[k] == new[k] for k in ("task", "mode", "repeat", "data_hash", "split_hash", "source_sha256"))
    adjusted = [mapping.get(r["run_id"], r) for r in original]
    assert len({(r["task"], r["mode"], r["repeat"]) for r in adjusted}) == 30
    return {
        "A-original": original,
        "B-infrastructure-adjusted": adjusted,
        "C-full-operational": original + startup + replacement,
    }


def augment(row):
    row = dict(row)
    root = Path(row["artifact_root"])
    report = json.loads((root / "summary.json").read_text())
    events = [json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()]
    repaired = {e["experiment"] for e in events if e["type"] == "recovery"}
    accepted = {r["id"] for r in report["experiments"] if r["status"] == "accepted"}
    row["recovery_distinct_experiments"] = len(repaired)
    row["recovery_successful_distinct_experiments"] = len(repaired & accepted)
    row["native_session_count"] = len(list((root / "opencollab").glob("[0-9]*_*.json")))
    shaping = row["context_shaping"]
    row["context_checks"] = len(shaping)
    row["context_length_changes"] = sum(
        e["observation"]["tokens_before"] != e["observation"]["tokens_after"] for e in shaping
    )
    identical = []
    repo = Repository(root, create=False)
    for experiment in report["experiments"]:
        attempts = experiment["attempts"]
        for earlier, later in zip(attempts, attempts[1:]):
            left = earlier["code"].removesuffix(".code.py")
            right = later["code"].removesuffix(".code.py")
            if left + ".runner.json" not in repo.registry or right + ".runner.json" not in repo.registry:
                continue
            a, b = repo.read_json(left + ".runner.json"), repo.read_json(right + ".runner.json")
            va, vb = repo.read_json(earlier["validation"]), repo.read_json(later["validation"])
            if a["input_hashes"] == b["input_hashes"] and va["passed"] and vb["passed"]:
                identical.append(
                    {
                        "experiment": experiment["id"],
                        "earlier": left,
                        "later": right,
                        "same_metric": va["value"] == vb["value"],
                        "both_valid": True,
                    }
                )
    row["identical_validated_retraining"] = identical
    row["run_kind"] = row.get("run_kind", "original_formal")
    return row


def summarize(rows):
    valid = sum(r["valid_experiments"] for r in rows)
    planned = sum(r["planned_experiments"] for r in rows)
    tokens = sum(r["charged_or_reserved_tokens"] for r in rows)
    wall = sum(r["wall_seconds"] for r in rows)
    eligible = [r for r in rows if r["final_holdout"] is not None]
    recovered = sum(r["recovery_successful_distinct_experiments"] for r in rows)
    repair_experiments = sum(r["recovery_distinct_experiments"] for r in rows)
    failures, roles, stops = Counter(), defaultdict(lambda: {"calls": 0, "tokens": 0}), Counter()
    for row in rows:
        failures.update(row["failure_types"])
        stops[row["stop_reason"]] += 1
        for role, values in row["role_usage"].items():
            roles[role]["calls"] += values["calls"]
            roles[role]["tokens"] += values["tokens"]
    mixed_tasks = len({r["task"] for r in rows}) > 1
    metric_summaries = {
        key: (
            {**stats([]), "not_pooled_across_tasks": True}
            if mixed_tasks and key in {"final_holdout", "best_validation", "generalization_gap"}
            else stats([r.get(key) for r in rows])
        )
        for key in METRICS
    }
    return {
        "rows": len(rows),
        "deliveries": sum(r["task_success"] for r in rows),
        "delivery_denominator": "included operational records; B is a post-hoc adjusted view",
        "delivery_rate": ratio(sum(r["task_success"] for r in rows), len(rows)),
        "valid_experiments": valid,
        "planned_experiments": planned,
        "experiment_opportunities": 3 * len(rows),
        "valid_experiment_completion_rate": ratio(valid, 3 * len(rows)),
        "experiment_acceptance_rate": ratio(valid, planned),
        "full_searches": sum(r["search_completed"] for r in rows),
        "search_completion_rate": ratio(sum(r["search_completed"] for r in rows), len(rows)),
        "charged_or_reserved_tokens": tokens,
        "wall_seconds": wall,
        "tokens_per_valid_experiment": ratio(tokens, valid),
        "time_per_valid_experiment": ratio(wall, valid),
        "model_calls": sum(r["model_calls"] for r in rows),
        "zero_request_records": sum(r["model_calls"] == 0 for r in rows),
        "model_admitted_records": sum(r["model_calls"] > 0 for r in rows),
        "reproduction_eligible": len(eligible),
        "reproductions_passed": sum(r["reproduction"] is True for r in eligible),
        "code_repairs": sum(r["code_repairs"] for r in rows),
        "evidence_repairs": sum(r["evidence_repairs"] for r in rows),
        "recovery_successes": recovered,
        "recovery_distinct_experiments": repair_experiments,
        "recovery_success_rate": ratio(recovered, repair_experiments),
        "identical_validated_retraining_count": sum(len(r["identical_validated_retraining"]) for r in rows),
        "duplicate_proposals": sum(r["duplicate_proposals"] for r in rows),
        "proposal_attempts": sum(r["proposal_attempts"] for r in rows),
        "duplicate_proposal_rate": ratio(
            sum(r["duplicate_proposals"] for r in rows), sum(r["proposal_attempts"] for r in rows)
        ),
        "failures": dict(failures),
        "stops": dict(stops),
        "role_usage": dict(roles),
        "native_sessions": sum(r["native_session_count"] for r in rows),
        "context_checks": sum(r["context_checks"] for r in rows),
        "context_length_changes": sum(r["context_length_changes"] for r in rows),
        "scientific_detection_accuracy": None,
        "scientific_detection_note": "No new ground-truth audit benchmark; rejection counts are not accuracy",
        "metrics": metric_summaries,
    }


def pairing(rows):
    assert len({(r["task"], r["mode"], r["repeat"]) for r in rows}) == len(rows)
    paired = []
    for task in sorted({r["task"] for r in rows}):
        for repeat in (1, 2, 3):
            group = {r["mode"]: r for r in rows if r["task"] == task and r["repeat"] == repeat}
            a, b = group["single"], group["multi"]
            direction = -1 if task in {"T1", "T4", "T5"} else 1
            delta = (
                None
                if a["final_holdout"] is None or b["final_holdout"] is None
                else direction * (b["final_holdout"] - a["final_holdout"])
            )
            paired.append(
                {
                    "task": task,
                    "repeat": repeat,
                    "single_run": a["run_id"],
                    "multi_run": b["run_id"],
                    "single_holdout": a["final_holdout"],
                    "multi_holdout": b["final_holdout"],
                    "winner": None
                    if delta is None
                    else "tie"
                    if abs(delta) <= 1e-12
                    else "multi"
                    if delta > 0
                    else "single",
                }
            )
    return paired


def write_table(directory, rows):
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "results.jsonl").write_text("".join(json.dumps(row, allow_nan=False) + "\n" for row in rows))
    fields = sorted(set().union(*(r.keys() for r in rows)))
    with (directory / "results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in r.items()} for r in rows)
    summary = {"overall": summarize(rows), "organizations": {}, "tasks": {}}
    for mode in ("single", "multi"):
        summary["organizations"][mode] = summarize([r for r in rows if r["mode"] == mode])
    for task in sorted({r["task"] for r in rows}):
        summary["tasks"][task] = {
            mode: summarize([r for r in rows if r["task"] == task and r["mode"] == mode])
            for mode in ("single", "multi")
        }
    (directory / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    if len(rows) == 30:
        pairs = pairing(rows)
        (directory / "paired-results.json").write_text(json.dumps(pairs, indent=2))
        summary["paired_wins"] = dict(Counter(r["winner"] or "missing" for r in pairs))
        (directory / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    return summary


def accounting(calls):
    measured = [c for c in calls if c["status"] == "settled"]
    result = {
        "calls": len(calls),
        "measured_calls": len(measured),
        "unknown_calls": len(calls) - len(measured),
        "known_input_tokens": sum(c["usage"]["input_tokens"] for c in measured),
        "known_output_tokens": sum(c["usage"]["output_tokens"] for c in measured),
        "known_total_tokens": sum(c["charged_tokens"] for c in measured),
        "unknown_reserved_tokens": sum(c["charged_tokens"] for c in calls if c["status"] != "settled"),
        "charged_or_reserved_tokens": sum(c["charged_tokens"] for c in calls),
        "known_list_price_cny": sum(c.get("list_price_estimate_cny") or 0 for c in measured),
        "actual_cash_cny": None,
        "per_run_package_deductions": None,
    }
    for key in ("reasoning_tokens", "cache_read_tokens", "cache_creation_tokens"):
        values = [c["usage"].get(key) for c in measured]
        result[key] = sum(values) if values and all(v is not None for v in values) else None
        result[key + "_coverage"] = sum(v is not None for v in values)
    return result


def analyze(original_results, manifest_path, startup_manifest, ledger_path, output):
    manifest_path, output = Path(manifest_path), Path(output)
    manifest = json.loads(manifest_path.read_text())
    startup = json.loads(Path(startup_manifest).read_text())
    frozen = json.loads(Path(manifest["original_manifest_path"]).read_text())
    references = json.loads(Path(frozen["reference_path"]).read_text())
    original_bytes = Path(original_results).read_bytes()
    original = [json.loads(line) for line in original_bytes.splitlines()]
    replacement = [
        extract_run(Path(manifest["run_root"]) / c["run_id"], c, references[c["task"]]["linear"])
        for c in manifest["runs"]
    ]
    launches = [
        extract_run(Path(startup["run_root"]) / c["run_id"], c, references[c["task"]]["linear"])
        for c in startup["runs"]
    ]
    for row in launches:
        assert row["model_calls"] == 0 and row["valid_experiments"] == 0
        row["run_kind"] = "zero_request_harness_startup_failure"
        row["failure_attribution"] = "Incremental funding facade incorrectly used as cumulative transport ceiling"
    original, replacement, launches = ([augment(r) for r in group] for group in (original, replacement, launches))
    views = compose_views(original, replacement, launches)
    output.mkdir(parents=True, exist_ok=False)
    (output / "original-results-unmodified.jsonl").write_bytes(original_bytes)
    summaries = {name: write_table(output / name, rows) for name, rows in views.items()}
    for task in ("T1", "T2", "T3", "T4", "T5"):
        case = {
            name: [
                {
                    k: r[k]
                    for k in (
                        "run_id",
                        "task_success",
                        "experiment_cards",
                        "experiment_path",
                        "failure_types",
                        "stop_reason",
                        "best_validation",
                        "final_holdout",
                        "auxiliary_metrics",
                        "audit_decisions",
                        "role_usage",
                        "reproduction",
                    )
                }
                for r in rows
                if r["task"] == task
            ]
            for name, rows in views.items()
        }
        (output / f"{task}-case-evidence.json").write_text(json.dumps(case, indent=2))
    state = json.loads(Path(ledger_path).read_text())
    before = json.loads((manifest_path.parent / "ledger-before.json").read_text())
    assert state["calls"][:530] == before["calls"][:530]
    assert state["pairs"] == before["pairs"] and state["authorization"] == before["authorization"]
    assert not state.get("active_pair")
    extra = [c for c in state["calls"] if c["run_id"] in {r["artifact_root"] for r in replacement}]
    costs = {
        "all_study_including_compatibility": accounting(state["calls"]),
        "original_history": accounting(state["calls"][:530]),
        "corrected_replacements": accounting(extra),
        "formal_and_replacements": accounting([c for c in state["calls"] if c["phase"] == "pilot"]),
    }
    assert costs["corrected_replacements"]["charged_or_reserved_tokens"] <= 600000
    assert costs["all_study_including_compatibility"]["charged_or_reserved_tokens"] <= 6200000
    (output / "resource-ledger-summary.json").write_text(json.dumps(costs, indent=2))
    sensitivity = {}
    for name, summary in summaries.items():
        s, m = (summary["organizations"][key] for key in ("single", "multi"))
        comparison = {
            "multi_token_reduction_fraction": 1 - m["charged_or_reserved_tokens"] / s["charged_or_reserved_tokens"],
            "single_valid_experiments": s["valid_experiments"],
            "multi_valid_experiments": m["valid_experiments"],
            "task_quality": {},
            "paired_wins": summary.get("paired_wins"),
        }
        for task, groups in summary["tasks"].items():
            a, b = (groups[mode]["metrics"]["final_holdout"] for mode in ("single", "multi"))
            direction = -1 if task in {"T1", "T4", "T5"} else 1
            delta = None if a["mean"] is None or b["mean"] is None else direction * (b["mean"] - a["mean"])
            comparison["task_quality"][task] = {
                "single": a,
                "multi": b,
                "winner": None
                if delta is None
                else "tie"
                if abs(delta) <= 1e-12
                else "multi"
                if delta > 0
                else "single",
            }
        sensitivity[name] = comparison
    (output / "sensitivity.json").write_text(json.dumps(sensitivity, indent=2))
    integrity = {
        "original_records": 30,
        "zero_request_startup_failures": 3,
        "corrected_replacements": 3,
        "total_operational_records": 36,
        "adjusted_cells": 30,
        "historical_call_prefix_preserved": True,
        "original_pairs_preserved": True,
        "global_authorization_unchanged": True,
        "original_results_sha256": file_hash(Path(original_results)),
        "copied_original_results_sha256": file_hash(output / "original-results-unmodified.jsonl"),
        "post_hoc_design": True,
        "cash_or_generic_fallback_authorized": False,
        "reproduction_eligible_replacements": sum(r["final_holdout"] is not None for r in replacement),
        "reproduction_passed_replacements": sum(r["reproduction"] is True for r in replacement),
    }
    (output / "integrity.json").write_text(json.dumps(integrity, indent=2))
    print(
        json.dumps({"views": {name: len(rows) for name, rows in views.items()}, "costs": costs, "integrity": integrity})
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-results", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--startup-manifest", required=True)
    parser.add_argument("--ledger", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    analyze(
        arguments.original_results, arguments.manifest, arguments.startup_manifest, arguments.ledger, arguments.output
    )
