import numpy as np
import pandas as pd
import pytest
from edma.contracts import Limits, Task, proposal_key, validate_card
from edma.data import ROW, TARGET, prepare
from edma.memory import Repository


def card(**changes):
    return {
        "hypothesis": "A linear model is a useful baseline",
        "source": "data-profile.json",
        "model": "linear",
        "parameters": {},
        "preprocessing": {"numeric_imputation": "mean", "scaling": "standard", "polynomial_degree": 1},
        "features": [],
        "rationale": "reference",
        "parents": [],
        "estimated_seconds": 5,
        **changes,
    }


@pytest.fixture
def task(tmp_path):
    rng = np.random.default_rng(42)
    x = rng.normal(size=120)
    frame = pd.DataFrame(
        {
            "x": x,
            "category": np.where(x > 0, "a", "b"),
            "missing": np.where(x > 1, np.nan, x),
            "label": (x > 0).astype(int),
        }
    )
    csv = tmp_path / "data.csv"
    frame.to_csv(csv, index=False)
    return Task(str(csv), "label", "Predict the binary label")


def test_profile_split_and_reproducibility(task, tmp_path):
    first = prepare(task, tmp_path / "a")
    second = prepare(task, tmp_path / "b")
    assert first["protocol"] == second["protocol"]
    ids = first["ids"]
    assert not set(ids["train"]) & set(ids["validation"])
    assert not set(ids["train"]) & set(ids["holdout"])
    assert len(set().union(*map(set, ids.values()))) == 120
    assert first["profile"]["rows"] == 96
    assert TARGET not in pd.read_csv(first["directory"] / "validation.csv")
    assert TARGET not in pd.read_csv(first["directory"] / "holdout.csv")
    assert ROW in pd.read_csv(first["directory"] / "train.csv")


def test_external_distribution_and_leakage(task, tmp_path):
    frame = pd.read_csv(task.csv)
    frame["future_outcome"] = frame["label"]
    frame.to_csv(task.csv, index=False)
    external = frame.drop(columns="label").copy()
    external["x"] += 10
    task.test_csv = str(tmp_path / "external.csv")
    external.to_csv(task.test_csv, index=False)
    result = prepare(task, tmp_path / "prepared")
    assert any("identical" in item for item in result["profile"]["warnings"])
    assert result["profile"]["external_test_shift"]["x"]["standardized_mean_difference"] > 5


def test_repository_tampering_and_reopen(tmp_path):
    repo = Repository(tmp_path / "run")
    repo.publish("card.json", card())
    repo.event("planned", experiment="e001")
    assert Repository(repo.root, create=False).read_json("card.json") == card()
    assert repo.verify_all() == 1
    assert repo.history()[0]["type"] == "planned"
    with pytest.raises(ValueError):
        repo.publish("card.json", {})
    repo.resolve("card.json").write_text("{}")
    with pytest.raises(ValueError, match="integrity"):
        repo.read_json("card.json")


def test_card_and_limit_boundaries():
    validate_card(card(), ["x"], set())
    assert proposal_key(card()) == proposal_key(card(hypothesis="different explanation"))
    assert proposal_key(card()) != proposal_key(
        card(preprocessing={"numeric_imputation": "median", "scaling": "none", "polynomial_degree": 2})
    )
    for bad in (
        card(features=["secret"]),
        card(parents=["unknown"]),
        card(parameters={"n_jobs": -1}),
        card(model="random_forest", parameters={"n_estimators": 100000}),
    ):
        with pytest.raises(ValueError):
            validate_card(bad, ["x"], set())
    for args in ({"total_tokens": 0}, {"repair_attempts": 2}, {"memory": "1g --privileged"}):
        with pytest.raises(ValueError):
            Limits(**args)


def test_bad_targets_fail_closed(task, tmp_path):
    frame = pd.read_csv(task.csv)
    frame["label"] = 1
    frame.to_csv(task.csv, index=False)
    with pytest.raises(ValueError, match="classification requires"):
        prepare(task, tmp_path / "prepared")
