"""Read-only collection, blinded deterministic review and training reproduction."""

import argparse
import csv
import json
import math
import random
import statistics
from pathlib import Path

import numpy as np
import pandas as pd
from edma.data import ROW, TARGET
from edma.evaluation.metrics import extract_run
from edma.execution.code_policy import inspect_code
from edma.memory import Repository
from edma.reproduction import reproduce
from edma.validation import score


def independent_partition_checks(raw, split, configuration):
    """Recheck subject/time isolation using original inputs, independently of LLM verdicts."""
    parts = [raw.iloc[split[k]] for k in ("train", "validation", "holdout")]
    column = configuration.get("split_column")
    checks = {}
    if "group" in configuration["split"]:
        groups = [set(part[column]) for part in parts]
        checks["group_overlap_zero"] = not any(
            groups[a] & groups[b] for a, b in ((0, 1), (0, 2), (1, 2)))
    if configuration["split"] == "time":
        times = [pd.to_datetime(part[column]) for part in parts]
        checks["chronological_order"] = bool(times[0].max() < times[1].min() < times[2].min()
                                             and times[1].max() < times[2].min())
    folds = split.get("folds", [])
    if folds:
        checks["cv_train_validation_disjoint"] = all(
            not set(f["train"]) & set(f["validation"]) for f in folds)
        checks["cv_holdout_isolated"] = all(
            not (set(f["train"]) | set(f["validation"])) & set(split["holdout"]) for f in folds)
        if column and "group" in configuration["split"]:
            checks["cv_group_overlap_zero"] = all(
                not set(raw.iloc[f["train"]][column]) & set(raw.iloc[f["validation"]][column]) for f in folds)
    return checks


def stats(values):
    valid = [v for v in values if isinstance(v, (int, float)) and math.isfinite(v)]
    return {"n": len(valid), "mean": statistics.mean(valid) if valid else None,
            "sample_sd": statistics.stdev(valid) if len(valid) > 1 else None,
            "median": statistics.median(valid) if valid else None,
            "min": min(valid) if valid else None, "max": max(valid) if valid else None}


def write(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def collect(root, output, *, reproduce_models=False):
    protocol = json.loads((root / "protocol-frozen.json").read_text())
    output.mkdir(parents=True, exist_ok=False)
    cells = protocol["runs"]
    shuffled = list(cells)
    random.Random(8675309).shuffle(shuffled)
    blinded = {c["run_id"]: f"C{i:03d}" for i, c in enumerate(shuffled, 1)}
    packets = output / "blinded-packets"
    packets.mkdir()
    rows = []
    for cell in cells:
        folder = root / "runs" / cell["run_id"]
        blind = blinded[cell["run_id"]]
        row = dict(cell, mode="multi", status="not_started", task_success=False,
                   final_holdout=None, valid_experiments=0, reproduction=None)
        record = {"identity": blind, "review_type": "uniform deterministic post-hoc review",
                  "checks": {}, "issues": [], "semantic_review_ground_truth": False}
        if not folder.exists():
            record["checks"]["run_exists"] = False
        elif (folder / "summary.json").exists() and (folder / "registry.json").exists():
            repo = Repository(folder, create=False)
            try:
                row = extract_run(folder, dict(cell, mode="multi"))
                repo.verify_all()
                record["checks"]["artifact_hashes"] = True
                frozen = protocol["tasks"][cell["task"]]
                record["checks"]["split_identity"] = row["split_hash"] == frozen["split_sha256"]
                record["checks"]["protocol_compliance"] = row["protocol_compliance"]
                record["checks"]["external_delivery"] = row["task_success"]
                record["task_constraints"] = {
                    k: protocol["tasks"][cell["task"]]["configuration"][k]
                    for k in ("description", "kind", "metric", "split", "split_column", "seed")}
                record["hypotheses"] = [
                    {k: h.get(k) for k in ("id", "status", "value", "observed_validation_value", "card")}
                    for h in json.loads((folder / "summary.json").read_text())["experiments"]]
                experiments = json.loads((folder / "summary.json").read_text())["experiments"]
                record["validation_warnings"] = sorted({warning for h in experiments for a in h["attempts"]
                    if a.get("validation") for warning in repo.read_json(a["validation"]).get("warnings", [])})
                row["deterministically_passed_experiments"] = sum(any(
                    repo.read_json(a["validation"])["passed"] for a in h["attempts"] if a.get("validation"))
                    for h in experiments)
                row["deterministic_completion_rate"] = row["deterministically_passed_experiments"] / 3
                row["acceptance_definition"] = (
                    "Native Controller acceptance: Full includes LLM audit; No-Audit is deterministic only. "
                    "Not a shared ground-truth scientific correctness label.")
                record["holdout"] = row["final_holdout"]
                record["metric"] = protocol["tasks"][cell["task"]]["configuration"]["metric"]
                selection = repo.read_json("selection.json") if "selection.json" in repo.registry else None
                record["selected_experiment"] = selection["experiment"] if selection else None
                record["interpretation"] = json.loads((folder / "summary.json").read_text())["analysis"][
                    "interpretation"]
                record["checks"]["selected_code_policy"] = (
                    not inspect_code(repo.resolve(selection["code"]).read_text()) if selection else None)
                split = json.loads((folder / "private-data/protocol.json").read_text())
                partitions = [set(split[k]) for k in ("train", "validation", "holdout")]
                record["checks"]["partition_disjoint"] = not any(
                    partitions[a] & partitions[b] for a, b in ((0, 1), (0, 2), (1, 2)))
                raw = pd.read_csv(frozen["configuration"]["csv"])
                record["checks"].update(independent_partition_checks(raw, split, frozen["configuration"]))
                if row["final_holdout"] is not None:
                    predictions = pd.read_csv(repo.resolve("final-holdout.predictions.csv"))
                    labels = pd.read_csv(folder / "private-data/labels.csv").set_index(ROW)[TARGET]
                    record["checks"]["prediction_alignment"] = predictions[ROW].tolist() == split["holdout"]
                    recomputed = score(record["metric"], labels.loc[predictions[ROW]], predictions)
                    record["checks"]["metric_recomputed"] = bool(np.isclose(
                        recomputed, row["final_holdout"], rtol=0, atol=1e-12))
                    record["recomputed_holdout"] = recomputed
                if cell["group"] == "no-audit":
                    assert row["role_usage"].get("auditor", {}).get("calls", 0) == 0
                row["llm_audit_calls"] = row["role_usage"].get("auditor", {}).get("calls", 0)
                row["llm_audit_evidence_coverage"] = row["evidence_coverage"] if cell["group"] == "full" else None
                required = ["task.json", "data-profile.json", "data-manifest.json", "selection.json",
                            "final-holdout.validation.json", "final-holdout.predictions.csv",
                            "final-holdout.execution.json", "framework-result.json", "provider-usage-final.json"]
                row["final_evidence_required"] = required
                row["final_evidence_present"] = [i for i in required if i in repo.registry]
                row["final_evidence_completeness"] = len(row["final_evidence_present"]) / len(required)
                row["budget_related_failure"] |= "_pool_exhausted" in row["stop_reason"]
                if row["task_success"] and reproduce_models:
                    try:
                        reproduction = reproduce(folder, root / "reproductions" / cell["run_id"])
                        row["reproduction"] = bool(
                            reproduction["validation"]["passed"] and reproduction["metric_matches"])
                    except Exception as error:
                        row["reproduction"] = False
                        record["issues"].append({"category": "reproduction", "error_type": type(error).__name__})
                record["checks"]["independent_training_reproduction"] = row["reproduction"]
            except Exception as error:
                row["analysis_error_type"] = type(error).__name__
                record["issues"].append({"category": "artifact_verification", "error_type": type(error).__name__})
                record["checks"]["artifact_hashes"] = False
        else:
            row["status"] = "failed_before_summary"
            record["checks"]["final_artifacts"] = False
        write(packets / f"{blind}.json", record)
        rows.append(row)
    write(output / "blinding-map.json", {blinded[c["run_id"]]: c["run_id"] for c in cells})
    write(output / "results.json", rows)
    with (output / "results.jsonl").open("w") as stream:
        for row in rows:
            stream.write(json.dumps(row, allow_nan=False) + "\n")
    columns = sorted(set().union(*(row.keys() for row in rows)))
    with (output / "results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(
            {k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in row.items()} for row in rows)
    summaries = []
    for task in sorted(protocol["tasks"]):
        for group in ("full", "no-audit"):
            selected = [r for r in rows if r["task"] == task and r["group"] == group]
            summaries.append({"task": task, "group": group, "scheduled": len(selected),
                "delivered": sum(r["task_success"] for r in selected),
                "not_started": sum(r["status"] == "not_started" for r in selected),
                **{key: stats([r.get(key) for r in selected]) for key in (
                    "final_holdout", "best_validation", "charged_or_reserved_tokens", "wall_seconds",
                    "valid_experiment_completion_rate", "deterministic_completion_rate",
                    "experiment_acceptance_rate", "training_seconds")}})
    write(output / "summary_by_task.json", summaries)
    write(output / "review-limitations.json", {
        "blind_review_scope": "Uniform hash/protocol/metric/prediction checks and optional fresh training reproduction",
        "group_metadata_and_audit_verdicts_withheld": True,
        "semantic_issue_accuracy": None, "defect_escape_rate": None,
        "reason": "No exhaustive independently labelled defect universe; automated integrity is not scientific truth",
        "posthoc_results_never_returned_to_agents": True,
    })
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--reproduce", action="store_true")
    args = parser.parse_args()
    collect(args.root, args.output, reproduce_models=args.reproduce)
