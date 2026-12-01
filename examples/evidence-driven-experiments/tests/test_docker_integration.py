import json
import os
import uuid

import pandas as pd
import pytest
from edma.budget import Pricing
from edma.contracts import Limits, Task
from edma.data import prepare
from edma.execution.runner import DockerRunner
from edma.validation import validate
from edma.workflow import run_with_opencollab
from sklearn.datasets import load_diabetes
from support import SOURCE, ScriptedModel, make_card

pytestmark = pytest.mark.skipif(
    os.environ.get("EDMA_DOCKER_TESTS") != "1", reason="Set EDMA_DOCKER_TESTS=1 to require real Docker isolation tests"
)


def test_actual_worker_classification_and_configuration_rejection(task, tmp_path):
    prepared = prepare(task, tmp_path / "data")
    runner = DockerRunner(task.image, task.limits)
    code = tmp_path / "candidate.py"
    code.write_text(SOURCE)
    result = runner.run(
        source=SOURCE, card=make_card(1), card_id="e001", task=task, prepared=prepared, directory=tmp_path / "execution"
    )
    checked = validate(
        execution=result, card=make_card(1), card_id="e001", source_path=code, prepared=prepared, task=task
    )
    assert checked["passed"], checked
    assert checked["value"] > 0.8
    metadata = json.loads((result.directory / "output" / "execution.json").read_text())
    assert metadata["resources"]["max_rss_kb"] > 0
    mismatch = make_card(0)
    bad_source = SOURCE.replace('card["model"]', '"linear"')
    rejected = runner.run(
        source=bad_source, card=mismatch, card_id="bad", task=task, prepared=prepared, directory=tmp_path / "mismatch"
    )
    assert rejected.exit_code != 0
    assert "differs" in (rejected.directory / "stderr.log").read_text()
    altered = make_card(1)
    altered["preprocessing"] = {"numeric_imputation": "median", "scaling": "none", "polynomial_degree": 2}
    transformed = runner.run(
        source=SOURCE,
        card=altered,
        card_id="features",
        task=task,
        prepared=prepared,
        directory=tmp_path / "transformed",
    )
    feature_check = validate(
        execution=transformed, card=altered, card_id="features", source_path=code, prepared=prepared, task=task
    )
    assert feature_check["passed"], feature_check
    mismatched = SOURCE.replace('card["preprocessing"]["numeric_imputation"]', '"mean"')
    bad_preprocessing = runner.run(
        source=mismatched,
        card=altered,
        card_id="wrong-preprocessing",
        task=task,
        prepared=prepared,
        directory=tmp_path / "wrong-preprocessing",
    )
    assert bad_preprocessing.exit_code != 0
    assert "imputation differs" in (bad_preprocessing.directory / "stderr.log").read_text()
    undeclared = SOURCE.replace(
        'parameters = dict(card["parameters"])', 'parameters = dict(card["parameters"]); parameters["C"] = 123'
    )
    bad_defaults = runner.run(
        source=undeclared,
        card=make_card(1),
        card_id="undeclared",
        task=task,
        prepared=prepared,
        directory=tmp_path / "undeclared",
    )
    assert bad_defaults.exit_code != 0
    assert "resolved model parameters differ" in (bad_defaults.directory / "stderr.log").read_text()


def test_actual_regression_worker(tmp_path):
    frame = load_diabetes(as_frame=True).frame.rename(columns={"target": "label"})
    csv = tmp_path / "regression.csv"
    frame.to_csv(csv, index=False)
    task = Task(str(csv), "label", "Regression smoke", kind="regression", metric="rmse")
    prepared = prepare(task, tmp_path / "data")
    runner = DockerRunner(task.image, task.limits)
    code = tmp_path / "candidate.py"
    code.write_text(SOURCE)
    card = make_card(1)
    result = runner.run(
        source=SOURCE, card=card, card_id="e001", task=task, prepared=prepared, directory=tmp_path / "execution"
    )
    checked = validate(execution=result, card=card, card_id="e001", source_path=code, prepared=prepared, task=task)
    assert checked["passed"], checked
    assert checked["value"] > 0


def test_actual_isolation_boundary(task, tmp_path, monkeypatch):
    runner = DockerRunner(task.image, Limits(memory="256m", pids=32))
    runner.preflight()
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    (inputs / "readonly.txt").write_text("unchanged")
    name = "edma-probe-" + uuid.uuid4().hex
    created = runner.command(*runner.create_arguments(name, inputs))
    assert created.returncode == 0, created.stderr
    cid = created.stdout.strip()
    monkeypatch.setenv("OPENCOLLAB_API_KEY", "unit-test-secret-not-forwarded")
    probe = """import json,os,pathlib,socket
r={"uid":os.getuid(),"credential_present":"OPENCOLLAB_API_KEY" in os.environ}
try: r["host_home"]=pathlib.Path("/root/.ssh").exists()
except PermissionError: r["host_home"]=False
for key,path in [("input_write","/input/readonly.txt"),("root_write","/etc/edma-probe")]:
    try: pathlib.Path(path).write_text("modified"); r[key]=True
    except OSError: r[key]=False
try: socket.create_connection(("1.1.1.1",443),timeout=.2); r["network"]=True
except OSError: r["network"]=False
paths=[("memory_max","/sys/fs/cgroup/memory.max"),("pids_max","/sys/fs/cgroup/pids.max")]
paths.append(("cpu_max","/sys/fs/cgroup/cpu.max"))
for key,path in paths:
    r[key]=pathlib.Path(path).read_text().strip()
pathlib.Path("/output/allowed.txt").write_text("allowed")
print(json.dumps(r))
"""
    try:
        assert runner.command("start", cid).returncode == 0
        observed = runner.command("exec", cid, "python", "-c", probe)
        assert observed.returncode == 0, observed.stderr
        result = json.loads(observed.stdout)
        assert result["uid"] == 65534
        assert not any(result[k] for k in ("credential_present", "host_home", "input_write", "root_write", "network"))
        assert result["memory_max"] == str(256 * 1024 * 1024)
        assert result["pids_max"] == "32"
        assert result["cpu_max"].split()[0] != "max"
        assert runner.command("exec", cid, "ln", "-s", "/etc/passwd", "/output/escape").returncode == 0
        collected = tmp_path / "collected"
        collected.mkdir()
        with pytest.raises(ValueError, match="unsafe output"):
            runner.collect_outputs(cid, collected)
        assert not (collected / "escape").exists()
    finally:
        runner.command("rm", "--force", cid)
    assert (inputs / "readonly.txt").read_text() == "unchanged"


def test_actual_timeout_cleanup(task, tmp_path):
    task.limits.execution_seconds = 1
    prepared = prepare(task, tmp_path / "data")
    source = (
        "from sklearn.pipeline import Pipeline\n"
        "def build_pipeline(frame, card, kind, seed):\n    while True:\n        pass\n"
    )
    result = DockerRunner(task.image, task.limits).run(
        source=source,
        card=make_card(0),
        card_id="timeout",
        task=task,
        prepared=prepared,
        directory=tmp_path / "execution",
    )
    assert result.timed_out and result.cleanup_complete
    assert result.exit_code != 0


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["single", "multi"])
async def test_real_framework_real_sandbox_multiple_experiments(task, tmp_path, mode):
    task.mode = mode
    if mode == "multi":
        frame = pd.read_csv(task.csv)
        frame.insert(0, "original_id", [f"train-{i:04d}" for i in range(len(frame))])
        frame.to_csv(task.csv, index=False)
        task.id_column = "original_id"
        task.test_csv = str(tmp_path / "unlabeled.csv")
        external = frame.drop(columns=task.target).head(12).copy()
        external[task.id_column] = [f"test-{i:04d}" for i in range(12)]
        external.to_csv(task.test_csv, index=False)
        task.sample_submission = str(tmp_path / "sample.csv")
        pd.DataFrame({task.target: [0] * 12, task.id_column: external[task.id_column].iloc[::-1].tolist()}).to_csv(
            task.sample_submission, index=False
        )
    result, report = await run_with_opencollab(
        task, tmp_path / "run", llm=ScriptedModel(mode), pricing=Pricing(0, 0, "TEST ONLY scripted transport")
    )
    assert result.ok, report
    assert len(report["experiments"]) == 3, report
    assert all(row["status"] == "accepted" for row in report["experiments"]), report
    assert report["application_success"], report
    assert report["final"]["holdout"]["passed"]
    if mode == "multi":
        assert report["final"]["external"]["passed"]
        submission = pd.read_csv(tmp_path / "run" / "artifacts" / "final-external.submission.csv")
        assert len(submission) == 12 and task.target in submission
        assert list(submission) == [task.target, task.id_column]
        assert submission[task.id_column].tolist() == [f"test-{i:04d}" for i in reversed(range(12))]
        assert report["external_prediction_success"] and report["submission_success"]
        from edma.reproduction import reproduce

        replay = reproduce(tmp_path / "run", tmp_path / "reproduced")
        assert replay["validation"]["passed"] and replay["metric_matches"], replay


def test_recorded_real_model_parameter_error_has_actionable_worker_diagnostics(tmp_path):
    from edma.cli import fixtures

    data = tmp_path / "fixtures"
    fixtures(data)
    task = Task.load(data / "synthetic.json")
    recorded = __import__("pathlib").Path(__file__).parent / "fixtures/real_failures"
    card = json.loads((recorded / "undeclared_logistic_n_jobs.card.json").read_text())
    source = (recorded / "undeclared_logistic_n_jobs.py.txt").read_text()
    prepared = prepare(task, tmp_path / "prepared")
    runner = DockerRunner(task.image, task.limits)
    runner.preflight()
    for identity, candidate in (
        ("recorded", source),
        ("mechanical-test-fix", source.replace("n_jobs=1", "n_jobs=None")),
    ):
        code = tmp_path / f"{identity}.py"
        code.write_text(candidate)
        execution = runner.run(
            source=candidate, card=card, card_id=identity, task=task, prepared=prepared, directory=tmp_path / identity
        )
        checked = validate(
            execution=execution, card=card, card_id=identity, source_path=code, prepared=prepared, task=task
        )
        if identity == "recorded":
            assert not checked["passed"] and execution.exit_code != 0
            warning = " ".join(checked["warnings"])
            assert '"n_jobs"' in warning and '"expected": null' in warning and '"actual": 1' in warning
        else:
            assert checked["passed"], checked
