"""Offline reference training and resource checks in the existing restricted Runner."""

import json
from pathlib import Path

import numpy as np

from ..contracts import Task, file_hash
from ..data import prepare
from ..execution.runner import DockerRunner
from ..validation import validate


def references(data, destination):
    data, destination = Path(data), Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).parents[1] / "execution/standard_pipeline.py"
    records = {}
    for folder in sorted(data.glob("T[1-5]")):
        task = Task.load(folder / "task.json")
        root = destination / folder.name
        root.mkdir()
        prepared = prepare(task, root / "private-data")
        runner = DockerRunner(task.image, task.limits)
        image = runner.preflight()
        records[folder.name] = {}
        for model in ("dummy", "linear"):
            directory = root / model
            directory.mkdir()
            card = {
                "hypothesis": "Prespecified deterministic reference; not an Agent experiment",
                "source": "data-profile.json",
                "model": model,
                "parameters": {},
                "preprocessing": {"numeric_imputation": "median", "scaling": "standard", "polynomial_degree": 1},
                "features": [],
                "rationale": "Fixed full-feature anchor; no adaptive selection",
                "parents": [],
                "estimated_seconds": 30,
            }
            (directory / "card.json").write_text(json.dumps(card, indent=2))
            validations, resources = [], []
            folds = prepared["protocol"].get("folds") or [prepared["ids"]]
            for index, split in enumerate(folds):
                fold = {**prepared, "ids": {**prepared["ids"], **{k: np.asarray(v) for k, v in split.items()}}}
                if len(folds) > 1:
                    fold["fold"] = index
                for partition in ["validation", "holdout"] if index == 0 else ["validation"]:
                    evaluation_data = prepared if partition == "holdout" else fold
                    result = runner.run(
                        source=source.read_text(),
                        card=card,
                        card_id=model,
                        task=task,
                        prepared=evaluation_data,
                        directory=directory / f"fold-{index}-{partition}",
                        partition=partition,
                    )
                    verification = validate(
                        execution=result,
                        card=card,
                        card_id=model,
                        task=task,
                        prepared=evaluation_data,
                        source_path=source,
                        partition=partition,
                    )
                    record = {"fold": index, "partition": partition, **verification, "seconds": result.seconds}
                    if (result.directory / "output/execution.json").exists():
                        record["resources"] = json.loads((result.directory / "output/execution.json").read_text())[
                            "resources"
                        ]
                        resources.append(record["resources"])
                    validations.append(record)
                    (directory / f"fold-{index}-{partition}.json").write_text(json.dumps(record, indent=2))
            cv = [v for v in validations if v["partition"] == "validation"]
            holdout = next(v for v in validations if v["partition"] == "holdout")
            all_valid = all(v["passed"] for v in validations)
            record = {
                "origin": "offline_deterministic_reference",
                "not_a_llm_run": True,
                "image": image,
                "source_sha256": file_hash(source),
                "split_sha256": prepared["protocol"]["id"],
                "passed": all_valid,
                "validation": float(np.mean([v["value"] for v in cv])) if all_valid else None,
                "fold_values": [v["value"] for v in cv],
                "holdout": holdout["value"],
                "execution_seconds": sum(v["seconds"] for v in validations),
                "fit_seconds": sum(v["pipeline_fit_seconds"] for v in resources),
                "max_rss_kb": max((v["max_rss_kb"] for v in resources), default=None),
                "details": validations,
            }
            records[folder.name][model] = record
            (directory / "reference.json").write_text(json.dumps(record, indent=2))
            (destination / "references.json").write_text(json.dumps(records, indent=2))
    return records
