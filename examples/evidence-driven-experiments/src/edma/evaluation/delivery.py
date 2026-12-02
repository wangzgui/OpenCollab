"""Trusted study adapters; official template details never enter the core Workflow."""

from pathlib import Path

import numpy as np
import pandas as pd

from ..memory import Repository


def external_delivery(root, identity, input_csv):
    repo = Repository(Path(root), create=False)
    if identity not in {"T3", "T5"}:
        return {"required": False}
    metadata = {"required": True, "passed": False, "adapter": identity}
    try:
        folder = Path(input_csv).parent
        template = pd.read_csv(folder / "original-submission.csv")
        research = pd.read_csv(repo.resolve("final-external.submission.csv"))
        result = template.copy()
        if identity == "T3":
            if (
                not template.id.is_unique
                or not research.id.is_unique
                or research.id.isna().any()
                or set(research.id) != set(template.id)
            ):
                raise ValueError("positive-probability adapter ID mismatch")
            values = research.set_index("id").loc[template.id, "probability_1"].to_numpy()
            if not np.isfinite(values).all() or not ((values >= 0) & (values <= 1)).all():
                raise ValueError("invalid positive-class probabilities")
            result["Machine failure"] = values
        else:
            external = pd.read_csv(folder / "test.csv")
            if (
                not template.datetime.is_unique
                or not external.datetime.is_unique
                or not external.record_id.is_unique
                or not research.record_id.is_unique
            ):
                raise ValueError("calendar adapter requires unique original and research IDs")
            if set(research.record_id) != set(external.record_id):
                raise ValueError("calendar adapter row mismatch")
            ids = external.set_index("datetime").loc[template.datetime, "record_id"]
            result["count"] = research.set_index("record_id").loc[ids, "count"].to_numpy()
            if not np.isfinite(result["count"]).all():
                raise ValueError("nonfinite external demand predictions")
        if len(result) != len(template) or list(result) != list(template):
            raise ValueError("official template format mismatch")
        destination = repo.root / "benchmark-external.csv"
        result.to_csv(destination, index=False)
        repo.publish("benchmark-external.submission.csv", source=destination)
        metadata.update(
            passed=True, rows=len(result), columns=list(result), artifact="benchmark-external.submission.csv"
        )
    except (KeyError, ValueError, OSError) as exc:
        metadata["error_type"] = type(exc).__name__
    repo.publish("benchmark-external.validation.json", metadata)
    return metadata
