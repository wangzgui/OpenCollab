"""Deterministic benchmark-specific preparation outside the scientific Workflow."""

import dataclasses
import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from ..contracts import Task, file_hash
from ..data import prepare


def prepare_suite(definitions, archives, destination, *, image="edma-worker:0.2"):
    definitions, archives, destination = Path(definitions), Path(archives), Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(Path(__file__), destination / "preparation-source.py")
    records = {}
    for identity, spec in json.loads(definitions.read_text()).items():
        folder = destination / identity
        folder.mkdir()
        archive = archives / spec["archive"]
        with zipfile.ZipFile(archive) as z:
            member = "parkinsons_updrs.data" if identity == "T4" else "train.csv"
            with z.open(member) as stream:
                raw = pd.read_csv(stream)
            train = raw.drop(columns=spec["exclude"]).copy()
            sampled = np.arange(len(train))
            if spec.get("sample_rows"):
                sampled, _ = train_test_split(
                    sampled, train_size=spec["sample_rows"], stratify=raw[spec["target"]], random_state=42
                )
                sampled = np.sort(sampled)
                train = train.iloc[sampled].reset_index(drop=True)
            np.save(folder / "sample-original-rows.npy", sampled)
            external = None
            if identity != "T4":
                with z.open("test.csv") as stream:
                    external = pd.read_csv(stream).drop(columns=spec["exclude"], errors="ignore")
                sample_name = "sampleSubmission.csv" if identity == "T5" else "sample_submission.csv"
                with z.open(sample_name) as stream:
                    sample = pd.read_csv(stream)
                sample.to_csv(folder / "original-submission.csv", index=False)
            if identity == "T5":
                for frame in (train, external):
                    stamps = pd.to_datetime(frame["datetime"], errors="raise")
                    frame.insert(0, "record_id", np.arange(len(frame)))
                    for column, values in {
                        "hour": stamps.dt.hour,
                        "dayofweek": stamps.dt.dayofweek,
                        "month": stamps.dt.month,
                        "year": stamps.dt.year,
                    }.items():
                        frame[column] = values
                sample = pd.DataFrame({"record_id": external.record_id, "count": 0.0})
            if identity == "T3":
                sample = pd.DataFrame({"id": external.id, "probability_0": 0.5, "probability_1": 0.5})
            train.to_csv(folder / "train.csv", index=False)
            task_record = {key: spec[key] for key in ("target", "kind", "metric", "split", "id_column", "description")}
            task_record.update(csv="train.csv", seed=42, image=image, folds=3)
            if spec.get("split_column"):
                task_record["split_column"] = spec["split_column"]
            if external is not None:
                external.to_csv(folder / "test.csv", index=False)
                sample.to_csv(folder / "sample_submission.csv", index=False)
                task_record.update(test_csv="test.csv", sample_submission="sample_submission.csv")
            if identity == "T3":
                task_record.update(
                    submission_type="probability",
                    probability_columns={"0": "probability_0", "1": "probability_1"},
                )
            task_record["limits"] = {
                "total_tokens": 200000,
                "stage_tokens": 32000,
                "history_trigger_tokens": 8000,
                "max_experiments": 3,
                "repair_attempts": 1,
                "evidence_repairs": 1,
                "global_recoveries": 6,
                "max_failures": 2,
                "max_steps": 12,
                "max_cost": 1.2,
                "wall_seconds": 900,
                "execution_seconds": 120,
                "cpus": 1,
                "memory": "2g",
                "pids": 64,
            }
            (folder / "task.json").write_text(json.dumps(task_record, indent=2))
            task = Task.load(folder / "task.json")
            prepared = prepare(task, folder / "private-split")
            split = prepared["protocol"]
            sets = {k: set(split[k]) for k in ("train", "validation", "holdout")}
            for a, b in (("train", "validation"), ("train", "holdout"), ("validation", "holdout")):
                assert not sets[a] & sets[b]
            groups, times = {}, {}
            if task.split_column:
                values = train[task.split_column]
                if task.split == "time":
                    stamps = pd.to_datetime(values)
                    times = {
                        k: {"min": str(stamps.iloc[list(v)].min()), "max": str(stamps.iloc[list(v)].max())}
                        for k, v in sets.items()
                    }
                    assert times["train"]["max"] < times["validation"]["min"]
                    assert times["validation"]["max"] < times["holdout"]["min"]
                else:
                    partition_groups = {k: set(values.iloc[list(v)]) for k, v in sets.items()}
                    groups = {k: len(v) for k, v in partition_groups.items()}
                    assert not any(
                        partition_groups[a] & partition_groups[b]
                        for a, b in (("train", "validation"), ("train", "holdout"), ("validation", "holdout"))
                    )
                    for fold in split.get("folds", []):
                        assert not set(values.iloc[fold["train"]]) & set(values.iloc[fold["validation"]])
                        assert not set(values.iloc[fold["validation"]]) & partition_groups["holdout"]
            record = {
                "task": identity,
                "source": spec["source"],
                "acquisition": "user-provided archive",
                "license": "CC BY 4.0" if identity == "T4" else "Kaggle competition terms; no redistribution",
                "license_verification": "UCI official page"
                if identity == "T4"
                else "Exact competition redistribution terms not independently readable; raw data remain private",
                "archive_sha256": file_hash(archive),
                "member_sha256": {
                    i.filename: __import__("hashlib").sha256(z.read(i.filename)).hexdigest()
                    for i in z.infolist()
                    if not i.is_dir()
                },
                "preparation_sha256": file_hash(destination / "preparation-source.py"),
                "definitions_sha256": file_hash(definitions),
                "raw_rows": len(raw),
                "rows": len(train),
                "columns": list(train),
                "dtypes": {k: str(v) for k, v in train.dtypes.items()},
                "raw_missing": raw.isna().sum().to_dict(),
                "duplicates_without_id": int(raw.drop(columns=[spec["id_column"]], errors="ignore").duplicated().sum()),
                "excluded": spec["exclude"],
                "feature_columns": prepared["features"],
                "target_distribution": raw[task.target].value_counts().to_dict()
                if task.kind == "classification"
                else raw[task.target].describe().to_dict(),
                "split_sha256": split["id"],
                "partition_rows": {k: len(v) for k, v in sets.items()},
                "groups": groups,
                "times": times,
                "partition_classes": {k: prepared["y"].iloc[list(v)].value_counts().to_dict() for k, v in sets.items()}
                if task.kind == "classification"
                else None,
                "folds": [{k: len(v) for k, v in fold.items()} for fold in split.get("folds", [])],
                "reader_missing_tokens": "pandas default NA tokens; no target-informed imputation",
                "task_configuration": dataclasses.asdict(task),
            }
            (folder / "preflight.json").write_text(json.dumps(record, indent=2))
            records[identity] = record
    (destination / "data-preflight.json").write_text(json.dumps(records, indent=2))
    return records
