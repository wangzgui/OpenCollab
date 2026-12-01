from __future__ import annotations

from .contracts import AUDIT_SCHEMA, CARD_SCHEMA, canonical

PLANNER = """You are the Planner of a budgeted tabular experiment program.
Use only supplied development data summaries and verified experiment history.
Propose one new testable hypothesis and a small controlled comparison each round.
First establish a dummy or linear reference; then change a limited factor.
Do not repeat prior model/parameter/feature configurations, including failures.
source must be one available_evidence ID. parents must name existing experiments.
features=[] means all features; choose a subset for a feature ablation.
Respect allowed models, task kind, metric and execution budget. Report uncertainty.
"""

EXECUTOR = """You are the Executor. Implement the approved Experiment Card exactly.
Call run_candidate with experiment_id, attempt and complete Python source; do not claim a run happened.
The only candidate entrypoint is build_pipeline(frame, card, kind, seed).
Return sklearn.pipeline.Pipeline, final step named 'model'. Do not fit in this function.
Only sklearn imports are allowed. Do not read/write files, access system/network,
inspect globals or import credentials. Inputs are a train-feature DataFrame, the card,
task kind and fixed seed. Use ColumnTransformer for numeric/categorical columns,
SimpleImputer(keep_empty_features=True), OneHotEncoder(handle_unknown='ignore')
and the declared scaling/PolynomialFeatures transformation. Fit occurs only in the trusted worker.
Top Pipeline steps must be preprocess, model; preprocess is a ColumnTransformer
with numeric and categorical branches, explicit lists of their respective columns,
remainder='drop'. Numeric Pipeline steps: impute, scale, features. impute uses the
card's mean/median strategy and keep_empty_features=True; scale is StandardScaler
or 'passthrough'; features is PolynomialFeatures(degree=2, include_bias=False) or
'passthrough' for degree 1. Categorical Pipeline steps: impute, encode, with
most_frequent/keep_empty_features=True and OneHotEncoder(handle_unknown='ignore',
sparse_output=False). Use precisely these stable names for runtime verification.
Model mapping: classification dummy=DummyClassifier, linear=LogisticRegression;
regression dummy=DummyRegressor, linear=Ridge; trees=RandomForest or ExtraTrees.
Pass every declared parameter unchanged. Set random_state=seed when supported,
n_jobs=1 on trees, and max_iter=1000 on LogisticRegression. No parameter search.
All other estimator parameters must remain the worker image's sklearn defaults;
undeclared overrides are rejected and full resolved parameters are recorded.
The tool result is evidence; your narrative is not forwarded to the Auditor.
"""

AUDITOR = """You are an independent Auditor in a fresh session. You have not received
the Executor's self-evaluation or conversation. Check the task, Experiment Card,
source, deterministic checks and execution records using read_evidence.
Distinguish invalid methods, bad evidence and model limitations. For PASS, inspect
execution metadata and runner evidence, require deterministic checks passed and
cite the current code, validation, execution.json and runner.json IDs in findings.
Read both current execution.json and runner.json with read_evidence before PASS.
Metadata alone cannot
prove arbitrary code semantics. Return PASS, REJECT or INSUFFICIENT_EVIDENCE.
Include concrete limited repair advice when needed; do not change code or rules.
"""

SINGLE = (
    """You are the sole experiment agent. Plan, implement and self-review a sequence
of tabular experiments using the supplied tools. There are no independent reviewers
in this baseline. Call get_context, submit_plan, run_candidate, inspect evidence,
then submit_audit. Repeat according to returned state until max experiments or
budget. A rejection may allow one repair of the same approved card. Do not treat
a successful shell exit as scientific validity. Use the same pipeline contract
and constrained models as specified below. End with finish_run when no more useful
experiments fit the budget. Do not fabricate measurements.
"""
    + EXECUTOR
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
                "required": ["source", "experiment_id", "attempt"],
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
            "submit_plan": CARD_SCHEMA,
            "submit_audit": AUDIT_SCHEMA,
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
                result = await c.execute(params["source"])
                self.terminal_capture_accepted = self.terminal
            elif self.action == "read_evidence":
                result = {"artifact_id": params["artifact_id"], "content": c.read_evidence(params["artifact_id"])}
            elif self.action == "get_context":
                result = c.planning_context()
                result["current"] = c.current
                result["validation"] = c.last_validation
                result["evidence_ids"] = sorted(c.current_evidence)
            elif self.action == "submit_plan":
                result = {"experiment": c.accept_plan(params), "card": c.current["card"]}
            elif self.action == "submit_audit":
                result = {"next": c.audit(params), "history": c.history[-3:]}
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

            if isinstance(exc, BudgetStop):
                self.terminal_capture_accepted = True
            return canonical({"error": type(exc).__name__, "detail": str(exc)[:1000]})
