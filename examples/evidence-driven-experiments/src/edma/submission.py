"""Controller-owned ID and submission contracts; no competition-specific rules."""

import csv
from pathlib import Path

import numpy as np
import pandas as pd

from .data import ROW


def read_table(path, id_column=None):
    path = Path(path)
    if path.stat().st_size > 100 * 1024 * 1024:
        raise ValueError("input CSV exceeds 100MiB")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        names = next(csv.reader(stream), [])
    if not names or len(names) != len(set(names)) or any(len(n) > 100 for n in names):
        raise ValueError("empty, duplicate or excessively long CSV column names")
    frame = pd.read_csv(path, dtype={id_column: "string"} if id_column else None)
    if id_column and (id_column not in frame or frame[id_column].isna().any() or not frame[id_column].is_unique):
        raise ValueError("ID column must exist, be nonmissing and unique")
    return frame


def output_columns(task, labels):
    if task.submission_type == "label":
        return [task.target]
    mapping = task.probability_columns or {label: label for label in labels}
    if set(mapping) != set(labels) or len(set(mapping.values())) != len(labels):
        raise ValueError("probability column mapping must cover every class exactly once")
    if task.id_column in mapping.values() or ROW in mapping.values():
        raise ValueError("probability columns conflict with row identity")
    return [mapping[label] for label in labels]


def prepare_submission(task, external, labels, directory):
    columns = output_columns(task, labels)
    ids = external[task.id_column] if task.id_column else pd.Series(np.arange(len(external)))
    pd.DataFrame({ROW: np.arange(len(external)), "original_id": ids}).to_csv(
        directory / "external-ids.csv", index=False
    )
    template = None
    if task.sample_submission:
        template = read_table(task.sample_submission, task.id_column)
        expected = set(columns) | ({task.id_column} if task.id_column else set())
        if len(template) != len(external) or set(template) != expected:
            raise ValueError("sample submission row count or columns mismatch")
        if task.id_column and set(template[task.id_column]) != set(ids):
            raise ValueError("sample submission IDs differ from external test IDs")
        template.to_csv(directory / "submission-template.csv", index=False)
    return template


def build_submission(task, prepared, predictions, destination):
    directory = prepared["directory"]
    ids = pd.read_csv(directory / "external-ids.csv", dtype={"original_id": "string"})
    if (
        len(predictions) != len(ids)
        or ROW not in predictions
        or not predictions[ROW].is_unique
        or predictions[ROW].tolist() != ids[ROW].tolist()
    ):
        raise ValueError("submission predictions must match external row count and order")
    labels = prepared["protocol"]["labels"]
    columns = output_columns(task, labels)
    result = pd.DataFrame(index=np.arange(len(ids)))
    identity = task.id_column or ROW
    result[identity] = ids["original_id"] if task.id_column else ids[ROW]
    if task.submission_type == "label":
        values = predictions["prediction"].to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise ValueError("submission contains nonfinite predictions")
        if labels:
            if not np.equal(values, values.astype(int)).all() or not set(values).issubset(range(len(labels))):
                raise ValueError("submission has invalid encoded classes")
            result[task.target] = [labels[int(v)] for v in values]
        else:
            result[task.target] = values
    else:
        values = predictions[[f"probability_{i}" for i in range(len(labels))]].to_numpy(dtype=float)
        if (
            not np.isfinite(values).all()
            or not ((values >= 0) & (values <= 1)).all()
            or not np.allclose(values.sum(axis=1), 1, atol=1e-5)
        ):
            raise ValueError("submission probabilities must be finite, normalized and within [0,1]")
        result[columns] = values
    template_path = directory / "submission-template.csv"
    if template_path.exists():
        template = read_table(template_path, task.id_column)
        if task.id_column:
            result = result.set_index(identity).loc[template[identity]].reset_index()
        result = result[list(template.columns)]
    result.to_csv(destination, index=False)
    reloaded = read_table(destination, task.id_column)
    if len(reloaded) != len(ids) or list(reloaded) != list(result):
        raise ValueError("written submission contract mismatch")
    return {"passed": True, "rows": len(result), "columns": list(result), "type": task.submission_type}
