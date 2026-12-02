# EDMA-5 experimental protocol, version 1

This protocol is prepared before any Agent run on the five evaluation tasks.
V0.2 baseline is `6ac3d715`; scientific organization, prompts, model families,
Runner and deterministic acceptance rules are retained. Only official-model
compatibility, grouped CV required by the horse data, and study facilities were
added. This is not a V0.3 optimization. The pinned OpenCollab core is unchanged.

## Research questions and configurations

RQ1 compares task effectiveness, prediction and reliability under equal resource
authorization. RQ2 examines actual input growth, context shaping and role costs.
RQ3 studies evidence use, protocol compliance and observed audit interventions.
The main comparison is between whole organizations, not an isolated agent-count,
compression or independent-audit causal effect.

Single-Compressed uses one scientific role in one persistent Session. Multi-Full
uses separate Planner, Executor and independent Auditor Sessions. Both use the
same external memory, tools, allowed model families, template, Validator,
execution image, data and resource limits. Single self-review is not independent.
Multi stage caps and role-specific tools remain organizational differences.

All formal requests use official BigModel `glm-4.6v`, Chat Completions,
temperature 0 and thinking disabled. API acceptance and reported zero reasoning
tokens are observations, not proof of deterministic server internals. The model
alias does not pin an immutable serving revision. No fallback is authorized.
Text tabular summaries are used; no images, public notebooks, competition
solutions, additional training data or leaderboard feedback are permitted.

## Tasks, availability and preparation

| Task | Main metric | Protocol | Important constraints |
|---|---|---|---|
| T1 blueberry yield | MAE | Random 60/20/20 | Fruit measurements assumed observed; not pre-flowering forecasting |
| T2 horse outcome | Accuracy = micro-F1 here | Group holdout + StratifiedGroupKFold, 3 folds | Hospital number reserved for grouping; retrospective/treatment fields excluded |
| T3 machine failure | ROC AUC | Fixed stratified 30K sample, then 60/20/20 | Failure-mode flags and serial ID excluded; process/type inputs only |
| T4 Parkinson telemonitoring | MAE | Subject group split | New subjects; no motor_UPDRS; interpolated research outcomes |
| T5 bike demand | MAE, study-specific | Chronological approximately 60/20/20 | No casual/registered; fixed label-free calendar features; known weather conditional prediction |

T2 changed before evaluation because 1,178/1,235 rows share a hospital number
with another row (255 distinct numbers). The original dictionary says case
numbers may recur across treatments. Synthetic-derived identifiers do not prove
real shared identities; conservative isolation avoids assuming independence.
Group holdout is not exactly stratified; actual class counts are checked. CV
is stratified by class as far as group constraints permit. Fold scores are an
unweighted mean of independently fitted folds, not a pooled OOF statistic.

T2 excludes surgery performed, surgical_lesion, lesion_1/2/3 and cp_data. The
research prediction point is after initial clinical/exam measurements but before
treatment/outcome; retrospective surgical/autopsy information is unavailable.
T3 excludes TWF/HDF/PWF/OSF/RNF because they describe failure outcomes under the
source generator, not merely because they correlate with the target. Product ID
is a serial identifier; Type is retained. T4 permits known time since enrollment,
voice measures, age and sex but never subject ID as a feature. Its main MAE is
row-weighted; subject-wise MAE is supplementary. T5 uses hour, dayofweek, month
and year computed uniformly from datetime. Equal timestamps cannot cross splits.

Preparation reads the five user-provided archives without executing attached
text or extracting arbitrary paths. It records archive/member hashes, exact
preparation source, definitions, sample row indices, processed CSV hashes and
split identity. Feature exclusions are prespecified, not selected from Agent
performance. Full data and split manifests remain private. Duplicate feature
rows across different groups are reported, not automatically called leakage.

Kaggle competition terms apply to the four competition archives; exact
redistribution conditions were not independently readable from their dynamic
pages. No raw competition data are published. UCI Parkinson data are CC BY 4.0.
The underlying clinical and maintenance dictionaries support feature availability;
they do not transfer a separate license to Kaggle synthetic-derived archives.

## Resources, repetitions and run order

Each run receives 200,000 total tokens, 32,000 per Multi stage, max 3 cards,
1 code repair/card, 1 evidence repair/card, 6 global recoveries, max 2 failed
experiments, 900 seconds wall time, 120 seconds per execution attempt, 1 CPU,
2 GB memory, 64 PIDs and a 16 MiB output limit. Existing native step limits and
the common 36-physical-model-call cap are retained. CV execution time is shared
across folds of an attempt. Container input is read-only; network is disabled.
The engine does not support a swap cap. The exact image ID is frozen.

Data sampling, splits and training seeds are fixed at 42. Each task/mode has
three new independent Workflow runs with empty histories and independent output
directories. No cross-run memory or final holdout result is passed to any Agent.
Repeated runs measure model-execution variability under a fixed training split,
not cross-split uncertainty. Temperature zero does not remove server variation.

The manifest contains 15 ordered pairs and 30 cells. For repeat 1 each task uses
Single then Multi; repeat 2 uses Multi then Single. Repeat 3 uses Python
`random.Random(42)` to choose order for T1 through T5. All tasks in repeat 1 are
completed before repeat 2, then repeat 3. There is no best-of rerun selection.

## Funding and stopping

EDMA-5 has its own model-specific durable ledger. V0.1 and V0.2 Air histories are
untouched. User-authorized compatibility ceiling was increased from 50K to 150K,
including earlier failed tests; actual reported usage is 117,863 tokens. Formal
authorization is pending separate approval of the final manifest and global cap.
The suggested study cap is 4.8M including compatibility, reserving 1.2M of the
reported 6M model-specific package for later work. This is a proposal, not an
authorization. The generic 1,999,057-token balance is not automatically used.

The reused ledger API names its buckets smoke/pilot. In the independent EDMA-5
ledger these mean compatibility/formal evaluation respectively; the legacy word
pilot is an accounting key, not a change to the preregistered study design.
Study ID, manifest, task, repeat and organization identify every formal cell.

A complete pair requires 400K remaining authorization before it starts. Actual
unused tokens return after completion of the pair. Each member remains capped
at 200K. If the remaining study budget cannot cover two complete runs, no new
pair starts. The manifest then explicitly marks unrun cells. A 4.8M cap cannot
guarantee all 30 cells in their 6M formal worst case. Conditional sequential
admission, rather than changing one group's limit, handles that uncertainty.

Funding confirmation expires after 24 hours or at the recorded package cutoff.
The user confirmed December 4 expiry without an exact time; the local cutoff
conservatively uses the start of that day until an exact time is confirmed.
Requests are refused too close to expiry. Unknown usage retains its reservation
and stops requests. No zero-usage inference, cash fallback, automatic extra
authorization or provider/model switch is permitted. Infrastructure uncertainty
pauses the pair for user review; ordinary model failures remain outcomes.

Official pricing checked December 2: GLM-4.6V input/output/cache-hit rates are
CNY 1/3/0.2 per million below 32K input and 2/6/0.4 at 32K to 128K. The latter
rates bound admission cost. Estimates are not package deductions or cash invoices.

## Prespecified metrics and denominators

There is no weighted overall score and no arithmetic mean of MAE, AUC and accuracy.

| Dimension | Definition and interpretation |
|---|---|
| Task success | Native valid final delivery plus frozen-split compliance and required study submission adapter |
| Valid experiment completion | Accepted experiments / 3 prescheduled opportunities |
| Acceptance | Accepted experiments / planned cards; undefined if no card |
| Search completion | All 3 opportunities closed; report accepted/failed counts separately |
| Final delivery | Valid frozen-candidate holdout and required external predictions/templates; separate from search quality |
| Reproduction | Exact validation metric match after independent source/card re-execution; report eligible and attempted counts |
| Prediction | Accepted best validation, final holdout, per-experiment sequence and CV fold values |
| Generalization gap | sign × (validation − holdout), sign=+1 for maximization, −1 for minimization; positive means optimism |
| Baseline gain | sign × (run holdout − fixed Linear holdout), same task only |
| Efficiency | Actual tokens/calls/input lengths/LLM time/wall/training/execution time and observed worker RSS |
| Unit resources | Tokens or wall seconds / accepted experiments; undefined when zero accepted |
| Failures | Typed events, stop reason and recovery logs, retaining model, protocol, infrastructure and budget distinctions |
| Duplicate rate | Rejected duplicate proposals / (planned cards + rejected proposals) |
| Recovery success | Distinct repaired experiments later accepted / distinct experiments receiving a recorded recovery |
| Premature termination | Fewer than 3 closed opportunities; reason distinguishes prudent budget stopping from voluntary failure |
| Evidence | Registered citation count and correctness, required review-map coverage; not semantic correctness |
| Collaboration | Verified attempts / submitted attempts as a handoff proxy in Multi; Single is not assigned zero |
| Plan consistency | Attempts with declared-configuration check satisfied / submitted attempts |
| History use | Cards with earlier evidence/parents; this is a structural proxy, not proof of sound reasoning |
| Context | Native shaping before/after estimates, actual request lengths, per-role replayed character totals |

Exact repeated tool-result characters across distinct saved tool-call IDs are a
lexical redundancy proxy. They are not semantic redundancy tokens. Counts from
copied retry histories are deduplicated by tool-call identity. Missing provider
cache/reasoning fields are unknown. Role usage in Single remains one role;
imagined Planner/Executor token subdivisions are not inferred from its text.

T1/T4/T5 supplement MAE with RMSE and R²; T4 adds per-subject MAE, T5 per-hour
MAE. T2 supplements accuracy with Macro-F1 and per-class recall. T3 supplements
AUC with Average Precision, minority recall and balanced accuracy. Recall uses
native labels, without final-holdout threshold selection. Primary holdout labels
and all auxiliary holdout analyses stay outside adaptive planning.

Per-class recall arrays use the frozen training label encoder order, recorded in
[`label-mapping.json`](../verification/edma5/label-mapping.json). These mappings
contain class names only, without individual sample labels.

Scientific detection accuracy, false positives, diagnosis, remedy and unsupported
claim rates cannot be computed from unlabeled real audit opinions. They remain
undefined unless a human-authored, evidence-grounded coding record supplies truth.
Audit REJECT counts alone are not quality. Task case evidence and interventions
are retained for qualitative review. V0.2's 11 developed audit cases are not a
new independent confirmatory set. Supplementary audit evaluation is deferred
until after the main study and a separate resource decision.

## Analysis, reproduction and publication

Each cell has a raw JSONL/CSV row; unrun cells have status `not_run`, not an
invented zero score. Per-task/mode summaries retain n, mean, sample SD (undefined
for n<2), median and min/max. They report successes and failures among observed
runs and separate scheduled coverage. Within-task quality/token/time Pareto
analysis reports accepted workload. Task wins use direction-adjusted means with
valid-result counts; partial samples are explicit. Repeats are not independent tasks.

Fixed full-feature Dummy and Linear references are offline anchors, never given
to one group alone or used to choose a favorable Agent split. Their preflight
scores were inspected to verify functionality; exclusions and task identities
were based on semantics, not which organization performed better. Holdout access
by trusted preflight/evaluation scripts is not Agent access.

After formal runs, re-execute every accepted selected source/card in the exact
image. This is deterministic training reproduction, separate from stochastic
whole-LLM repetitions. Public evidence excludes raw training/test data, labels,
serialized models, candidate execution copies and credentials. Publication uses
lossless byte hashes and parts; full private repositories remain locally archived.

The sample is five selected tasks and three runs/mode each, with one model alias,
fixed splits and possible contamination from completed public competitions.
Small-sample results do not establish statistical significance, broad
generalization or independent causal value of an Auditor. No Kaggle submission,
upstream issue or PR is authorized by this study protocol.

## Final user authorization on December 2, 2026

The user approved the frozen study and increased its cumulative ceiling to
6,200,000 tokens: 200,000 compatibility and 6,000,000 formal. The measured
117,863 compatibility tokens remain charged. The user also confirmed that the
reported generic package applies to GLM-4.6V official API calls. No cash spending
is authorized. The earlier 4.8M proposal is retained as preparation history.
Only study authorization bounds changed before the first formal request; the
scientific protocol and all 30 cells remain unchanged. The approved manifest
records the new source identity and preserves the earlier manifest separately.

## Primary sources

- [Official model capabilities](https://docs.bigmodel.cn/cn/guide/models/vlm/glm-4.6v)
- [Official pricing](https://docs.bigmodel.cn/cn/guide/start/pricing.md)
- [Horse attribute dictionary](https://archive.ics.uci.edu/ml/machine-learning-databases/horse-colic/horse-colic.names)
- [Original maintenance data semantics](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset)
- [Parkinson data, interpolated outcomes and CC BY 4.0](https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring)
- Competition sources are recorded individually in `benchmarks/edma5/tasks.json`.
