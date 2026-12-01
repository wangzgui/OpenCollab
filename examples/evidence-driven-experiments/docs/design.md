# Design and data contracts

## Module responsibilities

| Module | Ownership |
|---|---|
| `contracts.py` | Task, Limits, supported schema and semantic card constraints |
| `data.py` | Deterministic profile, partition protocol and private labels |
| `application.py` | Experiment state, evidence transfer, attempts and selection |
| `agents.py` | Role prompts and explicit controller-backed Tool implementations |
| `workflow.py` | Actual OpenCollab workflow; independent multi sessions or one single session |
| `execution/` | Narrow source policy, Docker lifecycle and trusted worker |
| `validation.py` | Controller-owned scientific/format verification and metric recomputation |
| `audit.py` | Evidence reference checks and verdict semantics |
| `experiments.py` | Result/failure comparison and retain/rollback recommendations |
| `memory.py` | Immutable publication, integrity checking and event journal |
| `budget.py` | Native-usage-based application authorization and cost upper estimate |
| `reporting.py`, `cli.py` | Human/machine reports and local commands |

## State transitions

`planned -> executed -> verified -> audited -> accepted/failed`

A rejected or insufficient audit can return to execution exactly once, with the
same approved card and explicit repair feedback. The new source, outputs,
validation and audit use a new attempt identity. No artifact is overwritten.
An interrupted active experiment is retained as `interrupted`, not accepted.
Plan rejections are journaled; repeated planning failures terminate the run.
The Controller rejects duplicate candidate families/parameters/features across
history. A repair is not counted as a new scientific hypothesis.

## Experiment Card

`hypothesis`, `source` (published planning evidence ID), `model`, `parameters`,
`features` (empty means all), `preprocessing` (numeric imputation, scaling and
polynomial degree), `rationale`, `parents`, `estimated_seconds`.
Task, data hash, split identity, limits, candidate hash and runtime versions are
Controller-owned records, not values the Executor is allowed to redefine.
Supported parameter names are bounded; unsupported names fail before execution.

## Pipeline contract

Candidate source implements `build_pipeline(frame, card, kind, seed)` and returns
an sklearn Pipeline with final step named `model`. It only constructs the
pipeline: fitting, prediction, model serialization and runtime metadata are
owned by the trusted worker. Imports are restricted to sklearn; direct fitting,
filesystem helpers, dynamic introspection and system imports fail source checks.
This contract intentionally permits preprocessing/feature transformations while
keeping the experiment execution protocol fixed.

The worker verifies the exact final estimator class, declared estimator
parameters, preprocessing branches/column scope, imputation, scaling, degree,
seed and nested parallelism limits. Categorical imputation/encoding follow a
fixed explicit protocol. Quadratic expansion is limited to <=40 selected features.
All unspecified estimator parameters use the pinned image's sklearn defaults,
with explicit seed, single-job tree training and LogisticRegression max_iter=1000.
Undeclared overrides are rejected; the full resolved configuration is recorded.
Only training labels are mounted.
The host recomputes metrics from returned predictions against private labels.
Custom model architectures, arbitrary training scripts and custom metric Python
are outside this version's scope.

## Audit contract

`verdict`: PASS / REJECT / INSUFFICIENT_EVIDENCE; `findings`: claim/evidence-ID
pairs; `next_action`: bounded repair or follow-up recommendation.
For PASS, the Controller requires deterministic success, current code/validation/
execution/Runner citations, actual reads of current execution and Runner records,
and unchanged published artifacts. Read access is bounded to explicit text IDs;
there is no arbitrary file path reader or model deserializer.
An Auditor's judgment is still fallible; this protocol verifies grounding and
access discipline, not the truth of every interpretation.

## Resource and evidence ownership

Native Workflow accounting owns all session tokens, including structured-output
correction. Application authorization caps stage grants within a workflow-wide
token/cost envelope, reserves later-stage headroom and enforces finite experiments,
repairs, steps and wall time. The Runner caps per-job resources and output size.
Cancelling execution signals the Runner and waits for its owned container cleanup.
No subsequent audit may proceed while execution cleanup is uncertain.

Small contracts pass as JSON; large artifacts pass by published ID. The Auditor
receives source and deterministic verification, never the Executor conversation.
Read and write observations report actual repository changes to OpenCollab; they
are not used to invent successful execution. Candidate requests include experiment
and attempt identities, so identical code in different experiments is distinguishable.

Final model selection is frozen before holdout evaluation. Reproduction uses saved
split/labels/source and the recorded image identity. The host never executes a
candidate import or unpickles its serialized model.
