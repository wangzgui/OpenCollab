import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from edma.audit import verify_audit
from edma.budget import Budget, BudgetStop, Pricing
from edma.contracts import Limits, file_hash
from edma.data import ROW, prepare
from edma.execution.code_policy import inspect_code
from edma.execution.runner import DockerRunner, SandboxUnavailable
from edma.validation import validate
from test_data_memory import card

SOURCE = """from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
def build_pipeline(frame, card, kind, seed):
    return Pipeline([("model", LogisticRegression(random_state=seed, **card["parameters"]))])
"""


def evidence(task, tmp_path):
    prepared = prepare(task, tmp_path / "data")
    code = tmp_path / "candidate.py"
    code.write_text(SOURCE)
    directory = tmp_path / "execution"
    output = directory / "output"
    output.mkdir(parents=True)
    pd.DataFrame(
        {ROW: prepared["ids"]["validation"], "prediction": prepared["y"].iloc[prepared["ids"]["validation"]].to_numpy()}
    ).to_csv(output / "predictions.csv", index=False)
    record = {
        "card_id": "e001",
        "split_id": prepared["protocol"]["id"],
        "partition": "validation",
        "code_sha256": file_hash(code),
        "model": "linear",
        "parameters": {},
        "preprocessing": card()["preprocessing"],
        "features": prepared["features"],
        "seed": task.seed,
        "train_rows": len(prepared["ids"]["train"]),
    }
    (output / "execution.json").write_text(json.dumps(record))
    (output / "model.joblib").write_bytes(b"not loaded on host")
    execution = SimpleNamespace(
        directory=directory, exit_code=0, timed_out=False, cleanup_complete=True, sandbox_verified=True
    )
    return prepared, code, execution


def test_validator_recomputes_and_detects_misalignment(task, tmp_path):
    prepared, code, execution = evidence(task, tmp_path)

    def check():
        return validate(
            execution=execution, card=card(), card_id="e001", source_path=code, prepared=prepared, task=task
        )

    result = check()
    assert result["passed"] and result["value"] == 1
    predictions = execution.directory / "output" / "predictions.csv"
    frame = pd.read_csv(predictions)
    frame.iloc[::-1].to_csv(predictions, index=False)
    assert not check()["checks"]["row_alignment"]
    assert check()["value"] is None


@pytest.mark.parametrize("case", ["code", "config", "missing", "sandbox", "nan", "overlap"])
def test_verification_failures(task, tmp_path, case):
    prepared, code, execution = evidence(task, tmp_path)
    output = execution.directory / "output"
    if case == "code":
        code.write_text(SOURCE + "\n# modified")
    elif case == "config":
        record = json.loads((output / "execution.json").read_text())
        record["seed"] += 1
        (output / "execution.json").write_text(json.dumps(record))
    elif case == "missing":
        (output / "model.joblib").unlink()
    elif case == "sandbox":
        execution.sandbox_verified = False
    elif case == "overlap":
        prepared["ids"]["train"] = prepared["ids"]["validation"]
    else:
        frame = pd.read_csv(output / "predictions.csv")
        frame["prediction"] = np.nan
        frame.to_csv(output / "predictions.csv", index=False)
    result = validate(execution=execution, card=card(), card_id="e001", source_path=code, prepared=prepared, task=task)
    assert not result["passed"]


def test_code_policy_and_docker_contract(tmp_path, monkeypatch):
    assert not inspect_code(SOURCE)
    for source in (
        "import os\n" + SOURCE,
        SOURCE + "\nopen('/etc/passwd')",
        SOURCE.replace("return Pipeline", "frame.fit(); return Pipeline"),
    ):
        assert inspect_code(source)
    runner = DockerRunner("edma-worker:0.1", Limits())
    args = runner.create_arguments("edma-test", tmp_path)
    for flag in (
        "--network=none",
        "--read-only",
        "--user=65534:65534",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges:true",
    ):
        assert flag in args
    assert "readonly" in next(a for a in args if a.startswith("type=bind"))
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "unit-test-secret")
    assert "OPENCOLLAB_API_KEY" not in runner.environment()


def test_budget_and_audit_cannot_override_verifier():
    budget = Budget(Limits(total_tokens=10000, max_cost=0.01), Pricing(2, 10, "test rates"))
    assert budget.token_ceiling == 1000
    with pytest.raises(BudgetStop):
        budget.check(1000)
    audit = {"verdict": "PASS", "findings": [{"claim": "checked", "evidence": ["v.json"]}], "next_action": "continue"}
    assert verify_audit(audit, {"v.json"}, False)["verdict"] == "REJECT"
    assert verify_audit(audit, set(), True)["verdict"] == "INSUFFICIENT_EVIDENCE"


def test_missing_docker_never_executes_candidate(monkeypatch):
    import subprocess

    def unavailable(*args, **kwargs):
        raise FileNotFoundError("no docker")

    monkeypatch.setattr(subprocess, "run", unavailable)
    with pytest.raises(SandboxUnavailable):
        DockerRunner("image", Limits()).preflight()
