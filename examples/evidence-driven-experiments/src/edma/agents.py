from __future__ import annotations

import json
from pathlib import Path

from .contracts import audit_schema, canonical, experiment_card_schema

PLANNING_RULES = """Use only supplied development data summaries and verified experiment history.
Propose one new testable hypothesis and a small controlled comparison each round.
First establish a dummy or linear reference; then change a limited factor.
Do not repeat prior model/parameter/feature configurations, including failures.
source must be one available_evidence ID. parents must name existing experiments.
features=[] means all features; choose a subset for a feature ablation.
Respect allowed models, task kind, metric and execution budget. Report uncertainty.
Use observed error subgroups, shifts or target associations to justify your next hypothesis.
Declare optional transforms as op/inputs/reason. Supported signed log, ratio,
difference, product, training-frequency, missing indicator, training-quantile clip
and quartile binning are fit by the trusted worker on the current training fold.
Control one principal variable where possible; describe simultaneous changes explicitly.
Use model_parameter_contract for card.parameters. Empty parameters use defaults.
random_state, tree n_jobs and logistic max_iter are Controller-fixed: never declare
them as tunable parameters. Fix recent_plan_rejections before proposing again.
"""

PLANNER = "You are the Planner of a budgeted tabular experiment program.\n" + PLANNING_RULES

EXECUTION_RULES = """Execute the approved card with run_candidate(experiment_id, attempt).
Omit source for standard experiments: the Controller supplies the versioned sklearn pipeline.
Inspect validation diagnostics and correct only the failing part. For custom implementation,
source is complete Python text defining build_pipeline(frame, card, kind, seed).
frame is a train-feature DataFrame, card is a dict (use card["parameters"]), kind is
classification/regression and seed is an integer. Return an unfitted sklearn Pipeline.
Use read_evidence for current source and exact execution records.
"""

EXECUTOR = "You are the Executor.\n" + EXECUTION_RULES

AUDIT_RULES = """Check the task, Experiment Card,
source, deterministic checks and execution records using read_evidence.
Distinguish invalid methods, bad evidence and model limitations. For PASS, inspect
execution metadata and runner evidence, require deterministic checks passed and
cite the current code, validation, execution.json and runner.json IDs in findings.
evidence arrays contain ONLY exact artifact IDs. Put descriptions in claim.
For PASS, findings[0].evidence must include every required_pass_citations ID exactly as listed.
Use one to three concise findings; avoid repeating the same evidence in prose.
Flag a change of hypothesis, confounded comparison, unsupported causal attribution, selection bias,
adaptive validation or implausible generalization as issue=scientific. Cite specific artifacts.
Use issue=disagreement for unresolved conflicting evidence and issue=implementation for code defects.
For a first reference experiment, report validity and observed performance only.
Never claim causal improvement or a validated ablation without an actual baseline comparison.
Read both current execution.json and runner.json with read_evidence before PASS.
Task, card and validation are supplied. Read the current code with read_evidence if its body is absent.
Use the current_metadata_reads IDs to inspect current execution and Runner
evidence. Request both IDs in the same tool-call round when possible, then submit
the structured assessment. Never invent bare execution.json or runner.json IDs. If metadata was not
produced because execution failed preflight, return REJECT citing the current
code and validation; no metadata read can repair missing execution evidence.
Metadata alone cannot
prove arbitrary code semantics. Return PASS, REJECT or INSUFFICIENT_EVIDENCE.
Include concrete limited repair advice when needed; do not change code or rules.
"""

SCIENTIFIC_REVIEW = """Review the stated claim against the supplied protocol and observed record.
Check prediction-time feature availability, preprocessing fit scope, requested metric,
single-factor attribution, causal language, selective reporting, validation reuse and
uncertainty. Distinguish unavailable-at-prediction features from causal inference.
Choose the specific error category and a repair that addresses that error.
A consistent limited claim may PASS without additional imagined requirements.
Explain your diagnosis in claim, rather than copying the input conclusion.
Link each diagnosis to the original evidence and task constraints.
"""

AUDITOR = (
    "You are an independent Auditor in a fresh session. You have not received "
    "the Executor's self-evaluation or conversation.\n" + AUDIT_RULES + SCIENTIFIC_REVIEW
)

SINGLE = (
    """You are the sole experiment agent. Plan, implement and self-review a sequence
of tabular experiments using the supplied tools. There are no independent reviewers
in this baseline. Use the supplied initial profile. Call submit_plan, run_candidate, inspect evidence,
then submit_audit. Repeat according to returned state until max experiments or
budget. A rejection may allow one repair of the same approved card. Do not treat
a successful shell exit as scientific validity. Use the same pipeline contract
and constrained models as specified below. End with finish_run when no more useful
experiments fit the budget. Do not fabricate measurements.
When run_candidate returns controller_decision=repair, deterministic verification
already rejected that attempt: use the returned attempt number to repair immediately.
When submit_audit returns evidence_repair, inspect missing evidence and resubmit the audit only.
Do not submit an audit for a deterministically rejected attempt. next means that
the failed experiment is closed; plan a new one if limits allow.
"""
    + "\nPlanning contract:\n"
    + PLANNING_RULES
    + "\nExecution contract:\n"
    + EXECUTION_RULES
    + "\nSelf-review evidence contract (not independent review):\n"
    + AUDIT_RULES
    + SCIENTIFIC_REVIEW
)


class ControllerTool:
    default_timeout = None
    disable_outer_timeout = False

    def __init__(self, controller, action, *, terminal=False):
        self.controller, self.action, self.terminal = controller, action, terminal
        self.name = action
        schemas = {
            "run_candidate": {
                "type": "object",
                "additionalProperties": False,
                "required": ["experiment_id", "attempt"],
                "properties": {
                    "source": {"type": "string", "maxLength": 64000},
                    "experiment_id": {"type": "string"},
                    "attempt": {"type": "integer", "minimum": 0, "maximum": 1},
                },
            },
            "read_evidence": {
                "type": "object",
                "additionalProperties": False,
                "required": ["artifact_id"],
                "properties": {"artifact_id": {"type": "string", "maxLength": 100}},
            },
            "get_context": {"type": "object", "properties": {}, "additionalProperties": False},
            "submit_plan": experiment_card_schema(controller.task.kind, controller.prepared["features"]),
            "submit_audit": audit_schema(),
            "finish_run": {
                "type": "object",
                "additionalProperties": False,
                "required": ["reason"],
                "properties": {"reason": {"type": "string", "maxLength": 500}},
            },
        }
        self.parameters = schemas[action]
        self.description = {
            "run_candidate": (
                "Run one approved candidate in the restricted sandbox and obtain deterministic verification."
            ),
            "read_evidence": "Read one allowed immutable text evidence artifact; no arbitrary paths.",
            "get_context": "Get compact experiment memory, current state and remaining limits.",
            "submit_plan": "Submit one new Experiment Card for controller approval.",
            "submit_audit": "Submit evidence-linked self-audit and advance the controlled experiment loop.",
            "finish_run": "Stop planning and freeze the current experiment history.",
        }[action]
        self.terminal_capture_accepted = False
        self.invocations = 0

    def to_openai_schema(self):
        if self.action == "submit_audit":
            prefix = f"{self.controller.current['id']}.a{self.controller.attempt}" if self.controller.current else None
            self.parameters = audit_schema(self.controller.current_evidence, require_issue=True, current_prefix=prefix)
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": self.parameters},
        }

    async def execute_with_runtime(self, params, runtime):
        self.terminal_capture_accepted = False
        c = self.controller
        published_before = len(c.repo.registry)
        try:
            c.budget.check()
            if self.action == "run_candidate":
                if c.current is None or params["experiment_id"] != c.current["id"] or params["attempt"] != c.attempt:
                    raise ValueError("candidate does not match the current experiment/attempt")
                source = params.get("source")
                if source is None:
                    source = (Path(__file__).parent / "execution/standard_pipeline.py").read_text(encoding="utf-8")
                c.repo.event(
                    "implementation_selected",
                    experiment=c.current["id"],
                    attempt=c.attempt,
                    implementation="custom" if "source" in params else "standard",
                )
                result = await c.execute(source)
                if not result["passed"]:
                    c.last_controller_decision = c.reject_failed_execution()
                    result = {
                        "validation": result,
                        "controller_decision": c.last_controller_decision,
                        "experiment_id": c.current["id"] if c.current else None,
                        "attempt": c.attempt,
                        "feedback": c.current.get("repair_feedback") if c.current else None,
                    }
                else:
                    context = c.audit_context()
                    result = {
                        **result,
                        "current_metadata_reads": context["current_metadata_reads"],
                        "current_artifact_ids": context["current_artifact_ids"],
                        "required_pass_citations": context["required_pass_citations"],
                    }
                self.terminal_capture_accepted = self.terminal
                if c.current is None and (
                    len(c.history) >= c.task.limits.max_experiments or c.failures >= c.task.limits.max_failures
                ):
                    self.terminal_capture_accepted = True
            elif self.action == "read_evidence":
                content = c.read_evidence(params["artifact_id"])
                if params["artifact_id"].endswith(".json"):
                    content = json.loads(content)
                result = {"artifact_id": params["artifact_id"], "content": content}
            elif self.action == "get_context":
                result = c.memory_snapshot()
                result["current"] = c.current["id"] if c.current else None
                result["validation"] = c.last_validation
                result["evidence_ids"] = sorted(c.current_evidence)
                if c.last_validation and c.current:
                    context = c.audit_context()
                    result["current_metadata_reads"] = context["current_metadata_reads"]
                    result["required_pass_citations"] = context["required_pass_citations"]
            elif self.action == "submit_plan":
                result = {"experiment": c.accept_plan(params), "card": c.current["card"]}
            elif self.action == "submit_audit":
                decision = c.audit(params)
                result = {"next": decision, "memory": c.memory_snapshot()}
                if decision == "evidence_repair":
                    result["feedback"] = c.current["evidence_feedback"]
                    result["required_pass_citations"] = c.audit_context()["required_pass_citations"]
                if len(c.history) >= c.task.limits.max_experiments or c.failures >= c.task.limits.max_failures:
                    self.terminal_capture_accepted = True
            else:
                if c.current is not None:
                    raise ValueError("cannot finish with an active unaudited experiment")
                result = {"stop": params["reason"]}
                self.terminal_capture_accepted = True
            self.invocations += 1
            observations = getattr(runtime, "observations", None)
            if observations is not None:
                if len(c.repo.registry) > published_before:
                    observations.record_write(completed=True, changed=True, path=str(c.repo.registry_path))
                if self.terminal_capture_accepted:
                    observations.record_submission("Controller stage completed; evidence saved")
            return canonical(result)
        except Exception as exc:
            from .budget import BudgetStop
            from .execution.runner import SandboxUnavailable

            if isinstance(exc, SandboxUnavailable):
                c.infrastructure_stop = str(exc)
                self.terminal_capture_accepted = True
            elif isinstance(exc, BudgetStop):
                self.terminal_capture_accepted = True
            elif self.action == "submit_plan":
                c.record_plan_rejection(params, exc)
            return canonical({"error": type(exc).__name__, "detail": str(exc)[:1000]})
