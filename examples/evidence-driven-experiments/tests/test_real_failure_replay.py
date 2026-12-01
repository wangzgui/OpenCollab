"""Regression probes from real failed outputs; these are not new live-model results."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from edma.agents import ControllerTool
from edma.application import Controller
from edma.budget import Pricing
from edma.contracts import audit_schema, experiment_card_schema, validate_card
from edma.execution.code_policy import inspect_code
from edma.memory import Repository
from support import SOURCE, FixtureRunner, make_card

RECORDED = Path(__file__).parent / "fixtures/real_failures"


def test_recorded_parameters_rejected_in_schema_and_controller():
    from opencollab.application.schema_validate import validate, validate_schema

    card = json.loads((RECORDED / "invalid_parameter_card.json").read_text())
    schema = experiment_card_schema("classification", ["signal", "group"])
    assert not validate_schema(schema)
    assert validate(card, schema)
    with pytest.raises(ValueError, match="unsupported model parameter"):
        validate_card(card, ["signal", "group"], set(), "classification")
    corrected = {**card, "parameters": {"C": 1.0}}
    assert not validate(corrected, schema)
    validate_card(corrected, ["signal", "group"], set(), "classification")


def test_recorded_import_policy_returns_actionable_names():
    source = (RECORDED / "prohibited_imports.py.txt").read_text()
    errors = inspect_code(source)
    assert any("pandas" in e for e in errors) and any("numpy" in e for e in errors)
    corrected = source.replace("import pandas as pd\n", "").replace("import numpy as np\n", "")
    assert not inspect_code(corrected)


def test_recorded_descriptive_citations_fail_schema_and_exact_ids_pass():
    from opencollab.application.schema_validate import validate, validate_schema

    refs = [f"e001.a0.{suffix}" for suffix in ("code.py", "validation.json", "execution.json", "runner.json")]
    schema = audit_schema(refs)
    assert not validate_schema(schema)
    recorded = json.loads((RECORDED / "descriptive_evidence_audit.json").read_text())
    assert validate(recorded, schema)
    corrected = {
        "verdict": "PASS",
        "findings": [{"claim": "Execution verified; no causal improvement claim", "evidence": refs}],
        "next_action": "Retain as a reference experiment",
    }
    assert not validate(corrected, schema)
    corrected["findings"][0]["evidence"] = ["unknown.json"]
    assert validate(corrected, schema)


@pytest.mark.asyncio
async def test_same_controller_failure_routing_applies_to_single_tools(task, tmp_path):
    task.mode = "single"
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(fail_first=True), Pricing(0, 0, "TEST ONLY"))
    c.initialize()
    c.accept_plan(make_card(0))
    tool = ControllerTool(c, "run_candidate")
    runtime = SimpleNamespace(observations=None)
    failed = json.loads(
        await tool.execute_with_runtime({"experiment_id": "e001", "attempt": 0, "source": SOURCE}, runtime)
    )
    assert failed["controller_decision"] == "repair" and failed["attempt"] == 1
    assert c.current["attempts"][0]["audit"] == "e001.a0.audit.json"
    assert c.repo.read_json("e001.a0.audit.json")["origin"] == "controller_deterministic"
    succeeded = json.loads(
        await tool.execute_with_runtime({"experiment_id": "e001", "attempt": 1, "source": SOURCE}, runtime)
    )
    assert succeeded["passed"] and c.last_validation["passed"]
    assert len(c.current["attempts"]) == 2


def test_missing_candidate_is_protocol_failure_not_invented_python_source(task, tmp_path):
    c = Controller(task, Repository(tmp_path / "run"), FixtureRunner(), Pricing(0, 0, "TEST ONLY"))
    c.initialize()
    c.accept_plan(make_card(0))
    c.record_missing_candidate("stage stopped without source")
    assert not c.last_validation["checks"]["candidate_submitted"]
    assert c.current["attempts"][0]["code"] is None
    assert not list((c.repo.root / "artifacts").glob("*.code.py"))
