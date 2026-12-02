# EDMA V0.2 architecture and contracts

Development starts from 13c86ce2e75afd48af30f393a5c1c06e9e81c138. The framework
commit is 0d041faca476124d27f9e1d8ce9090decbfc166b. Historical V0.1 artifacts remain
in verification/live-v01. Their task success and failures retain their original meaning.

## Execution and agent responsibilities

Planner submits an Experiment Card with a hypothesis, source evidence, parent
experiments, controlled variable, model, bounded parameters, preprocessing and
optional feature recipes. Executor invokes run_candidate with experiment_id and
attempt. Omitting source selects execution/standard_pipeline.py. Its exact bytes
are archived and validated in every attempt. Source may be supplied as complete
Python defining build_pipeline(frame, card, kind, seed). frame is a training
feature DataFrame, card is a dictionary, kind is classification/regression, and
seed is an integer. Return an unfitted sklearn Pipeline. Docker remains the
execution boundary. Static diagnostics identify filename submissions, missing
entry points, card attribute mistakes, unsupported imports and dangerous operations.
Model classes, resolved parameters and preprocessing are checked before fitting.

The standard path reduces Executor's assembly work. Its remaining responsibilities
are implementation selection, preflight diagnosis, resource assessment and correction.
Custom implementations remain subject to the same contract. The value of a separate
Executor for standard tasks requires measurement. Scientific hypothesis generation,
error interpretation and evidence-based auditing remain model responsibilities.

Both Single and Multi receive the same tools and template. The single session
retains one scientific role and can use native history compression. Its organization
label is Single-Compressed when history_trigger_tokens is set, otherwise
Single-Persistent. Multi uses fresh Planner, Executor and independent Auditor
sessions. Both use the same external memory, Validator, budgets and repository.

## Failures and recovery

Planning, contract, execution, validation, evidence, scientific, infrastructure,
budget and audit-disagreement events have explicit evidence and experiment IDs.
Code repair changes an implementation of the same card and reruns training.
Evidence repair keeps the current attempt, verified source, card and outputs,
and permits one replacement assessment. Scientific findings close the current
experiment so a changed hypothesis must receive a new card. Unresolved
disagreements remain unaccepted. No model verdict overrides failed deterministic
checks. Only a preflight failure before creation of an execution directory may
be retried once. Uncertain isolation, cleanup or provider usage stops progression.

Code repair retains the legacy repair_attempts bound. evidence_repairs and
infrastructure_retries each allow zero or one retry. global_recoveries limits their
combined use. Experiment counts, workflow steps, physical provider calls, time,
cost and total tokens also bound all recovery paths.

## Completion and context

New experiment admission reserves planning, implementation, auditing and recovery
tokens. It compares these against 1.5 times the recent measured experiment cost.
A final evaluation time reserve uses observed execution time. Before training,
the audit reserve is at least three native estimated requests plus output room.
RunControl BudgetSnapshot supplies the request estimate. BudgetDecision retains
the native soft/hard ceiling. Reservation and release decisions are archived.

LLM token exhaustion prevents new requests. A previously accepted frozen candidate
can still receive deterministic final evaluation within the remaining wall time.
The report distinguishes complete, partial, unaccepted and failed runs.
Unknown provider charges remain blocking in the durable study ledger.

Compact memory carries the goal, best accepted result, completed experiments,
failures, source evidence and remaining resources. Full records remain addressable
by artifact ID. RunControl.history_trigger_tokens configures native history shaping.
Native context-shaping observations, budget snapshots, request source sizes and
reported cache usage are recorded. Compression utility must be assessed from
retained constraints and actual model behavior.

## Models and features

The CPU worker includes Dummy, LogisticRegression/Ridge, RandomForest, ExtraTrees,
HistGradientBoosting, LightGBM, CatBoost and XGBoost CPU. docker/boosting.lock pins
all transitive Python dependencies, and Dockerfile.boosting builds from the V0.1
image. Candidate execution retains its non-root, read-only, network-disabled,
CPU/memory/PID/timeout limits. Native categorical preprocessing uses imputation
and dense one-hot encoding for these bounded experiments. Per-model native
categorical modes are outside this implementation.

Optional transforms declare op, inputs and reason. Supported operations are
signed log1p, ratio (zero denominator becomes missing), difference, product,
frequency, missing indicator, training-quantile clipping and quartile binning.
Frequency maps and quantiles are fitted on each training fold and retained with
the model. Feature subsets and polynomial expansion remain available. Numeric
operations require numeric inputs. Target encoding is unavailable.

The saved model format is an edma-v02 dictionary containing the sklearn pipeline
and learned transform state. Candidate model files are never loaded on the host.
Source re-execution in the recorded image is the supported reproduction path.

## Evaluation and delivery

Task split may be random, group, time, kfold or stratified_kfold. Group/time requires
split_column, which is excluded from model features. Equal timestamps stay together.
Group identities do not cross partitions. Cross-validation reserves an untouched
holdout, independently fits each fold's transformations/model, records fold scores
and uses their unweighted mean for selection. This is a different statistic from
a single pooled out-of-fold score. Final independent evaluation fits development
data after CV, and uses fixed training data for the original random protocol.

Optional final_refit runs only after frozen selection and successful holdout
evaluation. It trains all allowed labeled rows for external prediction. Its
execution record identifies that scope. Holdout results never return to planning.

Metrics include accuracy, balanced accuracy, weighted/macro F1, macro precision,
macro recall, binary ROC AUC, log loss, RMSE, MAE and R-squared. Error reports
include class metrics, confusion matrices, residual summaries, observed subgroup
errors and validation prediction complementarity. Subgroup findings are
exploratory. The source and execution contract also applies to each CV fold.

## Scientific audit and study configuration

benchmarks/scientific-audit.json contains eleven explicitly synthetic cases,
including three normal controls. Ground truth and acceptable actions are authored
criteria, excluded from model input. The benchmark records precision/recall,
normal-case rejections, abstentions, strict evidence coverage, diagnosis/remedy
matches, tokens and latency. Exact category/action matching is a narrow metric.
It requires qualitative examination of the retained explanations.

The current V0.2 authorization is 1,200,000 tokens, including all earlier V0.2
calls and reservations. Its allocation is 300K preliminary work and 900K pilot
work. Each new frozen comparison cohort permits one independent run per mode;
the current task ceiling remains 200K per run. The durable ledger is
~/.local/state/edma/glm45air-v02.json. V0.1's 236,125 tokens remain historical.
An authenticated resource-package observation on 2026-12-02 reported 11,397,273
Air tokens, expiring December 4 at 17:14:40 China time. This is an account-level
observation, not a per-request bill or confirmation of cash spending.

A provider failure without usage stops further requests. A host-only recovery
may mark one unresolved request bounded_unknown when an authenticated aggregate
account observation bounds its possible charge. The complete request reservation
remains charged against authorization; no input/output usage is invented. The
original error and observation remain archived. Other unresolved reservations
continue to block admission. Account observations cannot establish exact per-call
cash costs or token splits.

## Running the version

Build the original pinned worker first, then its CPU extension.

```bash
docker build -t edma-worker:0.1 docker
docker build -f docker/Dockerfile.boosting -t edma-worker:0.2 docker
EDMA_DOCKER_TESTS=1 EDMA_BOOSTING_TESTS=1 pytest tests -q
python -m edma.cli audit-benchmark benchmarks/scientific-audit.json --funding /private/funding-v02.json --output /private/audit-run
python -m edma.cli freeze-pilot /private/obesity/v02-task.json --output /private/v02-freeze.json
python -m edma.cli run /private/obesity/v02-task.json --phase pilot --mode single --pilot-freeze /private/v02-freeze.json --funding /private/funding-v02.json --output /private/v02-single
python -m edma.cli run /private/obesity/v02-task.json --phase pilot --mode multi --pilot-freeze /private/v02-freeze.json --funding /private/funding-v02.json --output /private/v02-multi
```

Copy the task example beside the CSVs. Copy tasks/funding-v02.example.json to a
private directory and fill it from a current account confirmation. The checked-in
placeholder intentionally fails validation. Supply the credential only through
OPENCOLLAB_API_KEY. The optional build-constraints.txt pins the editable build
backend when installing with uv pip install --build-constraint.

For an explicit Multi-without-Auditor ablation, set audit_policy to
deterministic_ablation in a separately frozen task. Scientific review is omitted,
and the archived verdict origin is controller_ablation. Deterministic failures
remain ineligible. The ordinary single/multi production comparison uses required.
The current one-run-per-group ledger protects the authorized development pilot.
A later multi-configuration study needs its own explicit authorization and manifest.

The offline historical admission-boundary reproduction is executable with
pytest tests/test_v02.py -k native_request_admission. It runs the actual pinned
_request_output_limit method with the recorded budget numbers and makes no request.

CV scores aggregate every fold. Subgroup and complementarity diagnostics currently
refer to the first validation fold. Every fold retains predictions, execution,
resource metadata and its model so further pooled analysis is possible.

## Implementation map and regression evidence

| Responsibility | Owning implementation | Executable coverage |
|---|---|---|
| Typed cards and early source diagnostics | contracts.py, execution/code_policy.py | test_recorded_pilot_contract_errors, contract regressions |
| Declarative and controlled custom execution | agents.ControllerTool, execution/standard_pipeline.py, worker.py | test_workflow_uses_template_with_one_shared_tool_contract |
| Evidence-only correction and scientific rejection | application.Controller.audit | test_evidence_only_repair_then_compute_after_token_exhaustion, test_scientific_rejection_cannot_be_evidence_repaired |
| Completion reservation and hard admission | application.Controller, budget.Budget, workflow.py | test_audit_reserve_prevents_training, test_native_request_admission_reproduces_historical_boundary |
| Memory, provenance and independent evidence access | application.Controller.memory_snapshot/read_evidence, memory.Repository | test_memory_preserves_active_contract_and_fixed_constraints, test_real_card_and_code_are_valid_hypothesis_provenance |
| Model/feature construction and isolated training | execution/worker.py, DockerRunner, docker/boosting.lock | eight test_sandbox_boosters model/kind combinations |
| Time/group/CV partitions, fold-specific fit, final refit | data.prepare, Controller.execute/final_evaluation | test_split_isolation, test_crossvalidation_and_final_refit |
| Scientific review and explicit ablation | benchmark.py, agents.SCIENTIFIC_REVIEW, workflow.py | benchmark with normal controls; test_explicit_multi_auditor_ablation_has_no_llm_audit |
| Provider failure and unknown accounting | provider.SafeTransport, study_budget.StudyLedger | timeout, expiry, no retry, unknown usage and account-bound tests |

Source paths in this table are relative to src/edma unless otherwise stated.
Production review includes a schema-constrained reviewed_artifacts mapping for
current code, validation, execution and Runner IDs. PASS still requires actual
reads of the current execution and Runner records. The mapping neither fabricates
scientific findings nor overrides the deterministic Validator.

Model-specific preprocessing currently uses the common imputation/encoding path,
including one-hot categories for CatBoost; it does not claim native categorical
CatBoost training. Target encoding and automatic ensembles are unavailable.
Parameter comparison proceeds through bounded, separately recorded experiments;
there is no hidden inner hyperparameter search. Feature recipes are deliberately
small, hypothesis-linked and fit independently in each training fold.

### Second real-run diagnosis

The r2 comparison is retained as a failed development cohort. Task/profile IDs
were advertised but read_evidence incorrectly allowed only experiment evidence.
This caused wasted reads and stage exhaustion; it is an EDMA permission defect.
The public task/profile whitelist now matches the advertised tools, with private
manifests, labels, prediction CSVs and serialized models still denied.

Single r2 stopped with a progress summary after one accepted reference despite
stating an intention to continue. A plain-text completion is legal in the framework;
this observation alone does not establish a compaction implementation defect.
EDMA now uses the public BudgetDecision.final_prompt to append a compact live
Controller action after native shaping. This is observable request steering, not
a guarantee that a model cannot stop early. The model may explicitly finish with
a justified reason, and an unrequested prose stop remains visible in stop_reason.
The r3 cohort uses 32K stage caps in both modes, with unchanged 200K total caps,
three experiment opportunities, split, validator, worker and model configuration.
