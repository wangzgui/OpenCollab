import json

import numpy as np
import pandas as pd
import pytest
from edma.application import Controller
from edma.budget import Pricing
from edma.data import ROW, prepare
from edma.memory import Repository
from edma.reporting import write_report
from edma.submission import build_submission
from support import SOURCE, FixtureRunner, make_card


def external_task(task, tmp_path):
    frame = pd.read_csv(task.csv)
    frame.insert(0, "record_id", [f"{i:05d}" for i in range(len(frame))])
    frame[task.target] = frame[task.target].map({0: "class_a", 1: "class_b"})
    frame.to_csv(task.csv, index=False)
    external = frame.drop(columns=task.target).iloc[:10].copy()
    external["record_id"] = [f"{i:05d}" for i in range(100, 110)]
    task.id_column = "record_id"
    task.test_csv = str(tmp_path / "test.csv")
    task.sample_submission = str(tmp_path / "sample.csv")
    external.to_csv(task.test_csv, index=False)
    pd.DataFrame({"record_id": external["record_id"].iloc[::-1], task.target: "class_a"}).to_csv(
        task.sample_submission, index=False
    )
    return task


def test_original_ids_excluded_and_template_order_restored(task, tmp_path):
    task = external_task(task, tmp_path)
    prepared = prepare(task, tmp_path / "prepared")
    assert task.id_column not in prepared["features"]
    assert task.id_column not in prepared["profile"]["columns"]
    assert task.id_column not in pd.read_csv(prepared["directory"] / "external.csv")
    predictions = pd.DataFrame({ROW: range(10), "prediction": [0, 1] * 5})
    target = tmp_path / "submission.csv"
    checked = build_submission(task, prepared, predictions, target)
    result = pd.read_csv(target, dtype={"record_id": "string"})
    assert checked["passed"] and list(result) == ["record_id", task.target]
    assert result["record_id"].tolist() == [f"{i:05d}" for i in reversed(range(100, 110))]
    assert result[task.target].tolist() == ["class_b", "class_a"] * 5
    protocol = prepare(task, tmp_path / "second")["protocol"]
    assert protocol["id"] == prepared["protocol"]["id"]


@pytest.mark.parametrize("failure", ["duplicate_train", "duplicate_test", "wrong_sample_ids", "missing_sample_row"])
def test_bad_id_or_template_is_rejected(task, tmp_path, failure):
    task = external_task(task, tmp_path)
    path = (
        task.csv
        if failure == "duplicate_train"
        else task.test_csv
        if failure == "duplicate_test"
        else (task.sample_submission)
    )
    frame = pd.read_csv(path, dtype={task.id_column: "string"})
    if failure.startswith("duplicate"):
        frame.loc[1, task.id_column] = frame.loc[0, task.id_column]
    elif failure == "wrong_sample_ids":
        frame.loc[0, task.id_column] = "unknown"
    else:
        frame = frame.iloc[:-1]
    frame.to_csv(path, index=False)
    with pytest.raises(ValueError):
        prepare(task, tmp_path / "prepared")


def test_probability_submission_and_prediction_alignment(task, tmp_path):
    task = external_task(task, tmp_path)
    task.submission_type = "probability"
    task.probability_columns = {"class_a": "p_a", "class_b": "p_b"}
    pd.DataFrame({"record_id": [f"{i:05d}" for i in range(100, 110)], "p_b": 0.5, "p_a": 0.5}).to_csv(
        task.sample_submission, index=False
    )
    prepared = prepare(task, tmp_path / "prepared")
    predictions = pd.DataFrame({ROW: range(10), "prediction": 0, "probability_0": 0.7, "probability_1": 0.3})
    path = tmp_path / "submission.csv"
    assert build_submission(task, prepared, predictions, path)["passed"]
    result = pd.read_csv(path)
    assert list(result) == ["record_id", "p_b", "p_a"]
    assert np.allclose(result["p_a"], 0.7)
    with pytest.raises(ValueError, match="order"):
        build_submission(task, prepared, predictions.iloc[::-1], path)
    predictions["probability_0"] = -1
    with pytest.raises(ValueError, match="probabilities"):
        build_submission(task, prepared, predictions, path)


@pytest.mark.parametrize(
    "external,submission,success", [(False, False, False), (True, False, False), (True, True, True)]
)
def test_complete_success_requires_external_and_submission(task, tmp_path, external, submission, success):
    task.test_csv = "requested.csv"
    repo = Repository(tmp_path / "report")
    result = write_report(
        repo,
        task,
        [],
        {"best": "e001"},
        {},
        "test",
        {"holdout": {"passed": True}, "external": {"passed": external}, "submission": {"passed": submission}},
    )
    assert result["internal_experiment_success"]
    assert result["application_success"] is success


@pytest.mark.asyncio
async def test_controller_retains_holdout_when_external_execution_raises(task, tmp_path):
    task = external_task(task, tmp_path)

    class FailingExternal(FixtureRunner):
        def run(self, **kwargs):
            if kwargs["partition"] == "external":
                raise RuntimeError("test-only external failure")
            return super().run(**kwargs)

    c = Controller(task, Repository(tmp_path / "run"), FailingExternal(), Pricing(0, 0, "TEST ONLY"))
    c.initialize()
    c.accept_plan(make_card(0))
    await c.execute(SOURCE)
    refs = sorted(c.current_evidence)
    for suffix in ("execution.json", "runner.json"):
        c.read_evidence(next(ref for ref in refs if ref.endswith(suffix)))
    c.audit({"verdict": "PASS", "findings": [{"claim": "fixture", "evidence": refs}], "next_action": "next"})
    with pytest.raises(RuntimeError):
        await c.final_evaluation()
    report = c.finish("external_failed")
    assert report["internal_experiment_success"] and not report["application_success"]
    assert json.loads((c.repo.root / "summary.json").read_text())["final"]["holdout"]["passed"]
