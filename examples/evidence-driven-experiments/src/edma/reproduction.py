"""Deterministic source re-execution from saved evidence; no LLM transport."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .contracts import Limits, Task, file_hash
from .data import ROW, TARGET
from .execution.runner import DockerRunner
from .memory import Repository
from .validation import validate


def reproduce(root: Path, output: Path, experiment: str | None = None):
    original = Repository(root, create=False)
    original.verify_all()
    summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
    identity = experiment or original.read_json("selection.json")["experiment"]
    row = next(row for row in summary["experiments"] if row["id"] == identity)
    attempt = row["attempts"][-1]
    prefix = attempt["code"].removesuffix(".code.py")
    card = original.read_json(f"{identity}.card.json")
    recorded = original.read_json(f"{prefix}.runner.json")
    worker = Path(__file__).parent / "execution" / "worker.py"
    if file_hash(worker) != recorded["input_hashes"]["worker.py"]:
        raise ValueError(
            "trusted worker version changed; restore the recorded application revision before reproduction"
        )
    private = root / "private-data"
    for name, expected_hash in original.read_json("data-manifest.json").items():
        if Path(name).name != name or (private / name).is_symlink() or file_hash(private / name) != expected_hash:
            raise ValueError("private data snapshot integrity failure")
    protocol = json.loads((private / "protocol.json").read_text(encoding="utf-8"))
    labels = pd.read_csv(private / "labels.csv").set_index(ROW)[TARGET].sort_index()
    training = pd.read_csv(private / "train.csv")
    public = summary["task"].copy()
    public["limits"] = Limits(**public["limits"])
    task = Task(csv=str(private / "train.csv"), **public)
    task.image = recorded["image_id"]
    prepared = {
        "directory": private,
        "protocol": protocol,
        "features": [name for name in training if name not in {ROW, TARGET}],
        "y": labels,
        "ids": {
            name: np.asarray(protocol[key])
            for name, key in (("train", "train"), ("validation", "validation"), ("holdout", "holdout"))
        },
    }
    runner = DockerRunner(task.image, task.limits)
    runner.preflight()
    repo = Repository(output)
    source_path = original.resolve(attempt["code"])
    result = runner.run(
        source=source_path.read_text(encoding="utf-8"),
        card=card,
        card_id=identity,
        task=task,
        prepared=prepared,
        directory=repo.root / "execution",
    )
    checked = validate(
        execution=result, card=card, card_id=identity, source_path=source_path, prepared=prepared, task=task
    )
    folds = protocol.get("folds", [])
    if folds and checked["passed"]:
        scores = [checked["value"]]
        for index, split in enumerate(folds[1:], 1):
            fold = {
                **prepared,
                "fold": index,
                "ids": {**prepared["ids"], **{k: np.asarray(v) for k, v in split.items()}},
            }
            execution = runner.run(
                source=source_path.read_text(),
                card=card,
                card_id=identity,
                task=task,
                prepared=fold,
                directory=repo.root / f"fold-{index}",
            )
            verification = validate(
                execution=execution, card=card, card_id=identity, source_path=source_path, prepared=fold, task=task
            )
            repo.publish(f"fold-{index}.json", verification)
            if not verification["passed"]:
                checked.update(passed=False, value=None)
                break
            scores.append(verification["value"])
        if checked["passed"]:
            checked["value"] = float(np.mean(scores))
        checked["fold_values"] = scores
    for path in (result.directory / "output").iterdir():
        repo.publish(path.name, source=path)
    report = {
        "type": "deterministic_reproduction",
        "experiment": identity,
        "validation": checked,
        "original_metric": row["value"],
        "metric_matches": checked["value"] == row["value"],
        "source_sha256": file_hash(source_path),
        "image_id": task.image,
    }
    repo.publish("reproduction.json", report)
    repo._atomic(repo.root / "summary.json", report)
    return report
