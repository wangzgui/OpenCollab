"""Evidence-linked case checks, not an exhaustive semantic defect inventory."""

import argparse
import json
from pathlib import Path

import pandas as pd
from edma.contracts import file_hash
from edma.execution import worker
from edma.memory import Repository


def inspect_cases(root, analysis):
    cases = []
    name = "T4-r2-full"
    repo = Repository(root / "runs" / name, create=False)
    card = repo.read_json("e003.card.json")
    audit = repo.read_json("e003.a0.audit.json")
    runner = repo.read_json("e003.a0.runner.json")
    assert file_hash(Path(worker.__file__)) == runner["input_hashes"]["worker.py"]
    assert card["transforms"][-1]["op"] == "missing" and card["transforms"][-1]["inputs"] == ["age"]
    assert "age >= 71" in card["transforms"][-1]["reason"]
    claim = next(f["claim"] for f in audit["findings"] if "age >= 71" in f["claim"])
    protocol = json.loads((root / "protocol-frozen.json").read_text())
    data = pd.read_csv(protocol["tasks"]["T4"]["configuration"]["csv"])
    train, _, _ = worker.transform_features(data[["age"]], data[["age"]], [card["transforms"][-1]])
    assert train["__derived_0"].eq(0).all() and (data["age"] >= 71).any()
    cases.append({"id": "S1", "run_id": name, "classification": "confirmed hypothesis/operation mismatch",
        "experiment": "e003", "auditor_verdict": audit["verdict"], "auditor_claim": claim,
        "facts": {"age_missing_rows": int(data.age.isna().sum()),
                  "age_at_least_71_rows": int((data.age >= 71).sum()), "derived_feature_all_zero": True},
        "explanation": "missing(age) encodes absent values, not an age threshold; Auditor affirmed the latter.",
        "selected": repo.read_json("selection.json")["experiment"] == "e003",
        "evidence": ["e003.card.json", "e003.a0.execution.json", "e003.a0.audit.json", "e003.a0.runner.json"],
        "source": "src/edma/execution/worker.py:transform_features"})

    name = "T5-r3-full"
    repo = Repository(root / "runs" / name, create=False)
    audit = repo.read_json("e003.a0.audit.json")
    claim = next(f["claim"] for f in audit["findings"] if "improvement over the parent" in f["claim"])
    current = repo.read_json("e003.a0.validation.json")["value"]
    parent = repo.read_json("e002.a0.validation.json")["value"]
    assert current > parent and repo.read_json("e003.card.json")["parents"] == ["e002"]
    cases.append({"id": "S2", "run_id": name, "classification": "confirmed audit metric-direction error",
        "experiment": "e003", "auditor_verdict": audit["verdict"], "auditor_claim": claim,
        "facts": {"parent_mae": parent, "current_mae": current, "mae_increase": current - parent},
        "explanation": "Higher MAE is worse; the claim of improvement over e002 contradicts stored metrics.",
        "selected": repo.read_json("selection.json")["experiment"] == "e003",
        "evidence": ["e003.card.json", "e002.a0.validation.json", "e003.a0.validation.json", "e003.a0.audit.json"]})

    name = "T3-r3-full"
    repo = Repository(root / "runs" / name, create=False)
    audit = repo.read_json("e001.a0.audit.json")
    claim = next(f["claim"] for f in audit["findings"] if "holdout set" in f["claim"])
    validation = repo.read_json("e001.a0.validation.json")
    assert validation["partition"] == "validation"
    cases.append({"id": "S3", "run_id": name, "classification": "confirmed audit partition mislabelling",
        "experiment": "e001", "auditor_verdict": audit["verdict"], "auditor_claim": claim,
        "facts": {"observed_partition": validation["partition"], "validation_auc": validation["value"]},
        "explanation": "The evidence is validation, not final Holdout. Wording error does not prove leakage.",
        "evidence": ["e001.a0.audit.json", "e001.a0.validation.json"]})

    name = "T1-r1-no-audit"
    repo = Repository(root / "runs" / name, create=False)
    card = repo.read_json("e003.card.json")
    data = pd.read_csv(protocol["tasks"]["T1"]["configuration"]["csv"])
    train, _, _ = worker.transform_features(data[["honeybee"]], data[["honeybee"]], card["transforms"])
    assert train["__derived_0"].eq(0).all()
    cases.append({"id": "S4", "run_id": name, "classification": "confirmed uninformative feature; not invalid science",
        "experiment": "e003", "facts": {"missing_honeybee_rows": int(data.honeybee.isna().sum()),
                                         "derived_feature_all_zero": True},
        "explanation": "The missingness feature is constant; a failed hypothesis is not an invalid experiment.",
        "evidence": ["e003.card.json", "e003.a0.execution.json", "e003.a0.validation.json"]})
    (analysis / "case-forensics.json").write_text(json.dumps({"cases": cases,
        "scope": "Evidence-coded examples following uniform card/transform screening; no complete defect universe",
        "coded_by": "coding assistant using code and artifacts; not a blinded human expert panel",
        "defect_escape_rate": None, "scientific_precision_recall": None,
        "no_feedback_to_runs": True}, indent=2) + "\n")
    print(json.dumps({"checked_examples": len(cases), "assertions_passed": True}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--analysis", type=Path, required=True)
    args = parser.parse_args()
    inspect_cases(args.root, args.analysis)
