from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import metrics

from .contracts import file_hash
from .data import ROW
from .execution.code_policy import inspect_code


def score(metric: str, y, predictions: pd.DataFrame):
    prediction = predictions["prediction"].to_numpy()
    functions = {
        "accuracy": metrics.accuracy_score,
        "balanced_accuracy": metrics.balanced_accuracy_score,
        "mae": metrics.mean_absolute_error,
        "r2": metrics.r2_score,
    }
    if metric == "rmse":
        result = float(np.sqrt(metrics.mean_squared_error(y, prediction)))
    elif metric == "f1":
        result = float(metrics.f1_score(y, prediction, average="weighted", zero_division=0))
    elif metric in {"precision_macro", "recall_macro", "f1_macro"}:
        function = {
            "precision_macro": metrics.precision_score,
            "recall_macro": metrics.recall_score,
            "f1_macro": metrics.f1_score,
        }[metric]
        result = float(function(y, prediction, average="macro", zero_division=0))
    elif metric == "log_loss":
        columns = sorted((c for c in predictions if c.startswith("probability_")), key=lambda c: int(c.split("_")[-1]))
        result = float(metrics.log_loss(y, predictions[columns], labels=list(range(len(columns)))))
    elif metric == "roc_auc":
        result = float(metrics.roc_auc_score(y, predictions["probability_1"]))
    else:
        result = float(functions[metric](y, prediction))
    if not np.isfinite(result):
        raise ValueError("metric is not finite")
    return result


def validate(*, execution, card: dict, card_id: str, source_path: Path, prepared: dict, task, partition="validation"):
    checks, warnings = {}, []

    def check(name, condition):
        checks[name] = bool(condition)

    check("execution_success", execution.exit_code == 0 and not execution.timed_out and execution.cleanup_complete)
    check("sandbox_verified", execution.sandbox_verified)
    sets = [set(prepared["ids"][name]) for name in ("train", "validation", "holdout")]
    check("split_disjoint", not any(sets[a] & sets[b] for a, b in ((0, 1), (0, 2), (1, 2))))
    if "feature_hashes" in prepared:
        partition_hashes = [
            set(prepared["feature_hashes"].iloc[prepared["ids"][name]]) for name in ("train", "validation", "holdout")
        ]
        pairs = ((0, 1),) if partition == "validation" else ((0, 2), (1, 2))
        overlaps = sum(len(partition_hashes[a] & partition_hashes[b]) for a, b in pairs)
        if overlaps:
            warnings.append(
                f"{overlaps} identical feature hashes cross evaluation boundaries: "
                "review repeated-entity semantics; not by itself proof of leakage"
            )
    check("pipeline_builder_policy", not inspect_code(source_path.read_text(encoding="utf-8")))
    output = execution.directory / "output"
    check(
        "artifacts_complete",
        all(
            (output / name).is_file() and not (output / name).is_symlink()
            for name in ("predictions.csv", "execution.json", "model.joblib")
        ),
    )
    value, error_analysis = None, {}
    try:
        record_path = output / "execution.json"
        if record_path.stat().st_size > 1024 * 1024:
            raise ValueError("execution metadata too large")
        observed = json.loads(record_path.read_text(encoding="utf-8"))
        check("code_identity", observed["code_sha256"] == file_hash(source_path))
        expected = {
            "card_id": card_id,
            "split_id": prepared["protocol"]["id"],
            "partition": partition,
            "model": card["model"],
            "parameters": card["parameters"],
            "preprocessing": card["preprocessing"],
            "features": card["features"] or prepared["features"],
            "seed": task.seed,
            "train_rows": len(prepared["y"])
            if partition == "external" and task.final_refit
            else len(prepared["ids"]["train"]),
        }
        if (
            prepared["protocol"].get("folds")
            and partition != "validation"
            and not (partition == "external" and task.final_refit)
        ):
            expected["train_rows"] = len(prepared["y"]) - len(prepared["ids"]["holdout"])
        check("declared_configuration", all(observed.get(k) == v for k, v in expected.items()))
        if card.get("transforms"):
            check("transform_contract", observed.get("transforms") == card["transforms"])
        predictions = pd.read_csv(output / "predictions.csv")
        expected_ids = (
            prepared["ids"][partition]
            if partition != "external"
            else pd.read_csv(prepared["directory"] / "external.csv")[ROW].to_numpy()
        )
        check(
            "row_alignment",
            ROW in predictions and predictions[ROW].is_unique and predictions[ROW].tolist() == list(expected_ids),
        )
        check("prediction_shape", "prediction" in predictions and len(predictions) == len(expected_ids))
        check(
            "finite_predictions",
            "prediction" in predictions and np.isfinite(predictions.drop(columns=ROW).to_numpy(dtype=float)).all(),
        )
        probability = [name for name in predictions if name.startswith("probability_")]
        if probability:
            probabilities = predictions[probability].to_numpy()
            check(
                "valid_probabilities",
                ((probabilities >= 0) & (probabilities <= 1)).all()
                and np.allclose(probabilities.sum(axis=1), 1, atol=1e-5),
            )
        if task.kind == "classification":
            check("class_domain", set(predictions["prediction"]).issubset(set(prepared["y"])))
        if all(checks.values()) and partition != "external":
            labels = prepared["y"].iloc[expected_ids].to_numpy()
            value = score(task.metric, labels, predictions)
            if task.kind == "classification":
                error_analysis = {
                    "per_class": metrics.classification_report(
                        labels, predictions["prediction"], output_dict=True, zero_division=0
                    ),
                    "confusion_matrix": metrics.confusion_matrix(labels, predictions["prediction"]).tolist(),
                    "errors": int((labels != predictions["prediction"].to_numpy()).sum()),
                }
            else:
                residual = labels - predictions["prediction"].to_numpy()
                error_analysis = {
                    "mean_residual": float(residual.mean()),
                    "absolute_error_quantiles": np.quantile(abs(residual), [0.5, 0.9, 1]).tolist(),
                }
            if partition == "validation":
                features_file = f"fold-{prepared['fold']}-validation.csv" if "fold" in prepared else "validation.csv"
                frame = pd.read_csv(prepared["directory"] / features_file)
                prediction_values = predictions["prediction"].to_numpy()
                errors = (
                    (labels != prediction_values).astype(float)
                    if task.kind == "classification"
                    else abs(labels - prediction_values)
                )
                groups = []
                for name in prepared["features"][:30]:
                    values = frame[name]
                    if 1 < values.nunique() <= 15:
                        for level, positions in values.groupby(values, dropna=False).indices.items():
                            if len(positions) >= 10:
                                groups.append(
                                    {
                                        "feature": name,
                                        "level": str(level)[:80],
                                        "n": len(positions),
                                        "error": float(errors[positions].mean()),
                                    }
                                )
                error_analysis["highest_observed_subgroup_errors"] = sorted(groups, key=lambda g: -g["error"])[:5]
    except (ValueError, KeyError, OSError, TypeError) as exc:
        checks["readable_consistent_outputs"] = False
        warnings.append(f"{type(exc).__name__}: {str(exc)[:300]}")
    stderr = execution.directory / "stderr.log"
    if execution.exit_code != 0 and stderr.is_file() and not stderr.is_symlink():
        with stderr.open("rb") as stream:
            stream.seek(max(0, stderr.stat().st_size - 3000))
            warnings.append("worker_stderr_tail: " + stream.read().decode("utf-8", errors="replace"))
    warnings.append(
        "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    )
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "metric": task.metric,
        "value": value,
        "partition": partition,
        "error_analysis": error_analysis,
        "warnings": warnings,
    }
