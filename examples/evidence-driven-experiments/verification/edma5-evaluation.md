# EDMA-5 preparation and approval record

This is the initial preparation record, not a completed 30-run evaluation. At
that freeze no Agent had run on T1–T5; all 30 scheduled cells were `not_run` pending final user
confirmation. The frozen implementation is `e64c209e9012a5445d9170687bc9f296ab0d30de`,
based on V0.2 `6ac3d715`. OpenCollab remains pinned to
`0d041faca476124d27f9e1d8ce9090decbfc166b`.

December 2 update: the user approved 6.2M tokens and formal execution began.
One Single run completed; a pair credential-lifecycle defect paused further
calls. See the [incident and proposed recovery](edma5/formal-interruption.md).
The earlier preparation statistics and proposal below remain historical.

Later provider pause: nine cells ended, seven delivered and passed independent
metric reproduction, two failed at connection/timeout boundaries. Twenty-one
remain unstarted. [Connection evidence and accounting](edma5/provider-connection-pause.md)
do not establish the proxy as the root cause. Network settings remain unchanged.

[中文报告](edma5-evaluation.zh-CN.md) ·
[Protocol](../docs/edma5-experimental-protocol.md) ·
[Commands](../docs/edma5-usage.md) ·
[Frozen manifest](edma5/benchmark-manifest.json).

## Actual data preflight

All data came from the five user-provided archives, not public notebooks or
competition solutions. The preparation records original/member hashes, the
script snapshot, exclusions, actual types, missingness, processed inputs, fixed
sample indices and split identity. CSVs and private labels are not published.

| Task | Raw / prepared rows | Features | Train / validation / holdout | Main metric |
|---|---:|---:|---|---|
| T1 blueberry | 15,289 / 15,289 | 16 | 9,173 / 3,058 / 3,058 | MAE |
| T2 horse | 1,235 / 1,235 | 20 | CV train 661–664, validation 330–333; holdout 241 | Accuracy |
| T3 failures | 136,429 / 30,000 | 6 | 18,000 / 6,000 / 6,000 | ROC AUC |
| T4 Parkinson | 5,875 / 5,875 | 19 | 3,396 / 1,244 / 1,235 | MAE |
| T5 bike | 10,886 / 10,886 | 12 | 6,531 / 2,177 / 2,178 | MAE |

T2 requires a justified pre-freeze change: 255 hospital numbers, 1,178 rows in
repeated numbers and at most 46 occurrences per number. The original dictionary
identifies a case number that may recur. Conservative group holdout and three
StratifiedGroupKFold splits replace ordinary stratified CV. The data are
synthetic-derived, so repetition does not establish real patient identity.
Treatment/retrospective surgery, lesion and pathology fields are excluded.
The holdout contains 51 groups; the first CV train/validation contain 133/71.

T3 has 472 positives after fixed sampling, with 284/94/94 across partitions.
ROC AUC is defined in every partition. Outcome-type flags and the product serial
identifier are removed by prediction-time semantics. Type/process measurements
are retained. T4's 42 subjects split into 24/9/9, with no group overlap. Concurrent
motor_UPDRS is excluded; the main target is an interpolated research label.
T5's boundaries are March 9, 2012 08:00/09:00 and August 5, 2012 04:00/05:00,
so identical times do not cross partitions. Calendar derivations use no labels.
T1 assumes fruit measurements are available, avoiding an unsupported early-season
forecast interpretation. Neither correct grouping nor exclusions are credited
to an Auditor: the common trusted preparation enforces them for both groups.

[Data metadata](edma5/data-preflight.json) and
[availability/group checks](edma5/group-availability-checks.json) retain the
evidence. The classification `target_distribution` field describes raw input;
`partition_classes` describes the prepared partitions. T3 sampling counts above
are additionally recorded explicitly. Kaggle redistribution terms were not
independently readable from dynamic pages; the study publishes no raw data.
UCI Parkinson data have CC BY 4.0 attribution in the protocol.

## Fixed offline references and resource suitability

These are prespecified full-feature anchors, not Agent runs or independent
scientific audit decisions. The same recorded worker and Validator were used.
No reference result is supplied to one organization or adaptive Agent memory.

| Task | Dummy validation | Linear validation | Linear holdout |
|---|---:|---:|---:|
| T1 MAE | 1,100.4642 | 387.5062 | 371.1555 |
| T2 accuracy | 0.464786 | 0.667078 | 0.647303 |
| T3 AUC | 0.500000 | 0.816996 | 0.844286 |
| T4 MAE | 11.5850 | 10.4264 | 7.9753 |
| T5 MAE | 189.7224 | 142.6262 | 142.7537 |

All ten final reference preflights passed. For T2, the main validation value is
the unweighted mean of three independently fitted folds. Whole reference paths,
including holdout execution, took approximately 14–31 seconds/model. Observed
worker RSS maxima were 170,136 KiB (about 166.1 MiB); these are worker observations, not a
container-memory-peak claim. Current 1 CPU/2 GB/120-second limits were sufficient
for these fixed simple anchors, not a guarantee for every Agent candidate.

An initial new preflight harness incorrectly retained fold=0 during final
holdout execution. The Validator rejected mismatched scope/rows. The caller was
corrected to use the base prepared view for holdout; scientific Workflow and
Validator rules were unchanged. Both initial diagnostic results and the final
[reference results](edma5/references.json) are retained. Reprepared CSV bytes and
split hashes match those used by the reference runs; training was not repeated
just to change metadata formatting.

## GLM-4.6V integration and actual failures

The official model returned `glm-4.6v`. Text, Function Calling, multi-round tool
messages and native SDK Structured Output passed for 685 tokens. Thinking was
submitted as disabled and actual reasoning usage was reported as zero. Cache
creation usage is unreported. Protocol probes do not prove server determinism.

| Synthetic compatibility run | Actual result | Tokens |
|---|---|---:|
| First Single, 30K cap | Input reservation stopped before audit completion | 21,997 |
| First Multi, 19K cap | Audit output reduced to 368 tokens and truncated; recovery lacked budget | 15,829 |
| Second Single, 50K cap | Accepted experiment, final evaluation, exact reproduction | 25,501 |
| Second Multi, 50K cap | Independent audit, final evaluation, exact reproduction | 21,233 |

The user explicitly increased cumulative compatibility authorization from 50K
to 150K, preserving the earlier consumption. Prompts and scientific acceptance
were not changed between these attempts. Both successful smoke paths used one
candidate, so they establish minimal model-driven compatibility, not three-round
formal performance. Single used one Session and Multi three. Neither result
is a formal study observation.

Additional synthetic context-policy probes exercise actual native history
changes. The first two used a stateful tool with identical empty arguments and
were blocked by loop protection. They are probe-design failures, not established
model or framework defects. An indexed-request version using the already-existing
public continuation mechanism completed eight tool rounds with six history
changes. Native model-summary parsing is checked separately. All probe code,
results and failures are preserved with [real-provider evidence](live-edma5/index.json).
See [resource accounting](edma5-resource-analysis.md) for the final cumulative total.

## Frozen study and execution readiness

The manifest contains 15 paired units, 30 independent run IDs, three repetitions
per task/mode, fixed seed/data/image, `glm-4.6v`, thinking disabled, temperature
zero, 200K total tokens/run and 32K per stage. Other resource/recovery limits and
the interleaved order are specified in the protocol. Each run has its own
Workflow, Session history and Repository. The exact serving weights cannot be pinned.

T3's core artifact contains both class probabilities; a trusted study adapter
restores the original single positive-probability column. T5's trusted adapter
restores original datetime IDs from research record IDs. T1/T2 use their normal
templates. T4 has no external competition test and is accepted against its
group-isolated final holdout. These adapters are outside the core Workflow.

The full regression passed **100 tests in 334.65 seconds**, including actual
Docker and actual OpenCollab tests. The final statistics changes additionally
passed **8 targeted tests**. Earlier development failure XMLs remain available.
Root Ruff, four architecture contracts, dependency hygiene and framework pin
checks passed. The historical upstream full-suite timing issue was not rerun or
claimed fixed. The Agent prompts, Controller, Workflow, Runner, worker and core
Validator have no changes from V0.2; the relevant changes are limited to model
configuration/pricing, grouped split support, budget-scope extensibility and new
study utilities.

An actual unapproved batch-start check returned
`formal_manifest_requires_user_approval`: call count stayed 25 at that check,
no pair was created, and the formal output directory was absent. Later calls
were explicitly authorized synthetic context probes only. The formal ledger
still has no approved pairs. [Scheduled-cell preview](edma5/scheduled-cells/results.jsonl)
contains 30 `not_run` cells, not 30 fabricated observations.

## Required final decision

Proposed global authorization is **4.8M tokens including all compatibility use**:
150K compatibility ceiling plus 4.65M formal ceiling. This reserves 1.2M of the
reported model-specific 6M package for subsequent research. No generic balance
or cash fallback is enabled. A new pair requires room for two full 200K runs;
actual savings are reused for later pairs. Because 30 formal runs have a 6M
worst case, 4.8M does not guarantee all 30 in that worst case. Unrun cells remain
explicit and new pairs stop rather than changing one group's resources.

The final manifest and cap require user confirmation before the first formal
pair. Main-effect results, per-task cases, repeated-run SDs, trustworthiness
analysis and formal reproduction records are pending those runs. No conclusions
about Single versus Multi are drawn from preparation, and no issue, PR or
Kaggle submission was made.
