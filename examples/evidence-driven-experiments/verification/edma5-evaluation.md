# EDMA-5 final evaluation

All **30 predeclared runs** finished on December 2, 2026 (Asia/Shanghai):
**27 deliveries, 73 accepted experiments, 27/27 eligible deterministic training
reproductions passed**. No failed cell was rerun. Single had the better mean
Holdout score on all five tasks among available predictions; Multi consumed
40.32% fewer accounted tokens and 21.20% less summed run wall time. This is a
quality/resource trade-off in a small exploratory study, not general superiority.

[中文报告](edma5-evaluation.zh-CN.md) · [30 raw rows](edma5/final-results/results.csv) ·
[Task statistics](edma5/final-results/summary_by_task.json) ·
[Public run evidence](live-edma5-formal/index.json) ·
[Commands](../docs/edma5-usage.md) · [Protocol](../docs/edma5-experimental-protocol.md).

## 1. Questions and frozen setup

RQ1 examines delivery, experimental completion and predictive quality; RQ2
examines resources and context; RQ3 examines evidence and collaboration.
The comparison is complete organizational packages, not isolated agent count.
Five tasks × two organizations × three fresh runs = 30. Temperature 0 does not
guarantee provider determinism. Training/split seed stays 42.

GLM-4.6V, official BigModel Chat Completions, temperature 0, thinking disabled;
200K/run, 32K/stage, three experiments, one code and one evidence repair,
900 seconds/run, 120 seconds/execution, 1 CPU and 2GB. Same validator, model
library, inputs and worker image SHA-256 `3e60a5b072a59caef860cc83f8accc42c3bcaab65beaa534bd1fd2ac804fe58a`.
The application was frozen at `e64c209e`; authorization-only update `45c454f0`
and pair credential fix `cd2774a9` preceded the relevant resumed cells.
OpenCollab core stays `0d041faca476124d27f9e1d8ce9090decbfc166b` (0.9.6).
Every row retains its actual source/version; the first completed Single was kept.

The [full application regression](edma5/edma5-post-interruption-full.xml) passed
104 tests; the [host accounting policy suite](edma5/standing-policy-offline-tests.xml)
passed five offline tests. Test doubles are limited to software tests; all 30
formal rows use the real provider and OpenCollab Workflow.

The approved resumed [manifest](edma5/benchmark-manifest-recovery-proposed.json)
has SHA-256 `28a7a0cc0801553e3e7704c03cc86283c2d088ae18e63ff104a1bedd36911b75`.
Repeat 1 is S→M, repeat 2 M→S; repeat 3 order was drawn with seed 42 before
formal runs. Directories, Workflow/Session instances and memories are independent.
No previous run's results or Holdout outcomes enter another Agent's context.

## 2. Tasks, data and validation

| Task | Prepared labeled rows | Primary metric | Protocol |
|---|---:|---|---|
| T1 blueberry | 15,289 | MAE | Random 9,173 / 3,058 / 3,058 |
| T2 horses | 1,235 | Accuracy | Group Holdout 241; development 994, stratified group 3-fold |
| T3 machine failures | 30,000 fixed sample | ROC AUC | Stratified 18,000 / 6,000 / 6,000 |
| T4 Parkinson | 5,875, 42 subjects | MAE | Rows 3,396 / 1,244 / 1,235; subjects 24 / 9 / 9 |
| T5 bikes | 10,886 | MAE | Chronological 6,531 / 2,177 / 2,178 |

T2's repeated hospital identifiers motivated conservative case grouping before
freeze; identifiers are not proven unique real animals in synthetic data.
T3 has 284/94/94 positives, excludes failure-type outcome flags and Product ID.
T4 excludes subject ID and simultaneous motor_UPDRS; subject overlap is zero.
T5 excludes casual/registered and uses shared target-free calendar features.
T1 assumes fruit measurements are available. T5 conditions on supplied weather;
it is not unconditional long-range forecasting or original Kaggle RMSLE ranking.
Kaggle archives were user-supplied and remain private under competition terms;
UCI attribution/license and acquisition hashes are in [preflight](edma5/data-preflight.json).

All ten offline Dummy/Linear references passed; [reference results](edma5/references.json)
remain external anchors. Agents never received one organization's reference or
another run's results selectively. Holdout was evaluated after selection froze.
T2 final fitting uses all 994 development rows; CV fits only its respective
training folds. Consequently its validation/Holdout gap is not a pure fixed-fit
overfitting estimate. Other tasks' recorded Holdout training stays their configured
training partition. There is no adaptive use of Holdout outcomes.

## 3. Main results

| Task / metric | Single mean ± sample SD (n) | Multi mean ± sample SD (n) | Deliveries S / M |
|---|---:|---:|---:|
| T1 / MAE ↓ | 355.0796 ± 4.5240 (3) | 366.1527 ± 8.7911 (3) | 3/3 / 3/3 |
| T2 / Accuracy ↑ | 0.6459 ± 0.0024 (3) | 0.6196 ± 0.0346 (3) | 3/3 / 3/3 |
| T3 / ROC AUC ↑ | 0.8950 ± 0.0435 (3) | 0.8824 ± 0.0348 (3) | 3/3 / 3/3 |
| T4 / MAE ↓ | 7.8757 ± 0.1248 (3) | 7.9237 ± 0.1218 (2) | 3/3 / 2/3 |
| T5 / MAE ↓ | 116.8437 ± 36.6423 (2) | 141.9580 ± 1.4781 (2) | 2/3 / 2/3 |

Scores use only valid predictions; n is explicit. Missing values are not zeros.
The T4 and T5 missing scores arise from recorded connection failures. Five
task means favor Single; within the 13 repeats where both delivered, descriptive
paired counts are Single 9, Multi 3, tie 1. These are not 13 independent tasks.
No cross-task arithmetic average of MAE/accuracy/AUC or significance claim is made.

T4 has unequal successful-repeat coverage: on the **two matched repeats**,
Single mean MAE is 7.9457 and Multi 7.9237, reversing the tiny available-case
mean difference. The five available-case wins must not be called five stable
matched-task wins. See [matched means](edma5/final-results/matched-by-task.json).
The raw protocol_compliance field checks frozen splits and applicable passed
validation checks; it does not mean a failed run completed all scientific steps.

| Measure | Single-Compressed | Multi-Full |
|---|---:|---:|
| Successful deliveries / scheduled | 14/15 | 13/15 |
| Accepted experiments / opportunities | 37/45 | 36/45 |
| Accepted / admitted experiments | 37/39 | 36/38 |
| Completed all three opportunities | 11/15 | 10/15 |
| Tokens including retained reservations | 1,669,469 | 996,342 |
| Model calls including failed requests | 261 | 215 |
| Sum of run wall times, seconds | 2785.33 | 2194.97 |
| Tokens per accepted experiment | 45120.78 | 27676.17 |
| Seconds per accepted experiment | 75.28 | 60.97 |
| Evidence repair events | 12 | 0 |
| Code repair events | 0 | 4 |

Delivery success differs from completing all three experimental opportunities:
only 21/30 completed full search. Acceptance denominators are admitted cards;
opportunity completion uses 45/group. Overall completion is 73/90, not 27×3.
The 13 matched successful pairs still show 39.29% fewer Multi tokens and 20.41%
less wall time; this descriptive workload-matched check does not discard failed
runs from the primary results. Mean, sample SD, median, min/max and valid n are
preserved for each task/group in JSON/CSV.

## 4. Five task cases

- **T1:** Single explored CatBoost/LightGBM/HistGradientBoosting while Multi often
  stayed linear or used feature variants. Multi won repeat 1, Single repeats 2/3.
  Multi repeat 3 stopped after one accepted experiment at a planning-failure
  limit. More roles did not ensure broader or better experimental exploration.
- **T2:** CV fold results and group Holdout expose small-sample variability.
  Multi repeat 3 selected CV accuracy 0.6730 but reached Holdout 0.5809;
  Single's full-feature linear reference frequently remained competitive.
  Single repeat 1 delivered after only one accepted experiment and a loop stop.
  These observations do not prove validation overfitting or a stable gain.
- **T3:** Both operated with legal pre-failure inputs and AUC, never outcome flags.
  Single repeat 1 stopped at 188,321 tokens because the next input reservation
  left insufficient output headroom, yet finalized two accepted experiments.
  Later Single boosting runs reached Holdout AUC 0.9257/0.9141. Multi repeat 3
  reached AUC 0.9135 but native-label minority recall was 0; AUC alone therefore
  does not establish usable failure alerts. No Holdout threshold was tuned.
- **T4:** Correct group separation was shared Controller behavior, not an Auditor
  achievement. Single mean MAE 7.8757 versus Multi 7.9237 is small relative to
  repeat variation and unequal n. Multi repeat 1 failed during its audit request;
  there is no clinical validity claim from 42 subjects and interpolated labels.
- **T5:** Both first repeats failed at the provider boundary. Single repeat 3
  used HistGradientBoosting and reached MAE 90.9337, whereas Multi's delivered
  runs stayed around 141–143 using linear feature variants. At hour 17, the
  Single repeat-3 MAE was 235.75 versus Multi 344.89. These are final diagnostic
  observations, not evidence fed back into planning. One favorable repeat is not
  a stable performance guarantee; Single's n=2 SD is 36.64.

## 5. Reliability, audit and collaboration

Event counts include 13 planning failures, one budget stop, three infrastructure
failures and three evidence dispositions; they are event counts, not disjoint
run rates. Zero recorded contract/execution/validation failures is conditional
on this tool-constrained task suite. There were 12 Single evidence-repair events,
with no code-repair retraining. Multi had four code-repair events.

[Forensics](edma5/final-results/retraining-forensics.json) confirms all four Multi
retry pairs had identical Runner input hashes, both passed deterministic
validation, and their metric was unchanged. Three followed an absent valid
Auditor assessment; one followed an audit false alarm. Thus the current recovery
dispatch still performs redundant training after some audit failures.
This is an EDMA application/interaction finding, not an OpenCollab bug claim.

The cleanest false alarm is T5-r2-multi/e002: the first audit rejected the
quadratic temperature feature because PolynomialFeatures was passthrough, but
the separate trusted transform had already generated `__derived_0` for temp×temp.
The [first execution](live-edma5-formal/T5-r2-multi/artifacts/e002.a0.execution.json)
records that feature, and unchanged inputs later received PASS. Correct citation
syntax therefore does not prove correct evidence interpretation. This is one
manually inspected case, not an error-rate benchmark with complete ground truth.
Scientific recall, precision, false-positive and diagnosis accuracy remain NA.

The actual frozen Multi implementation uses **new role/stage Sessions**, not
three persistent Sessions for an entire run: 4–12 Session files/run, 135 total.
Single has one persistent compressed Session/run, 15 total. Native context checks
were 353/42 for Single/Multi; actual estimated-length changes were 313/0.
Single rungs were 108 auto_compact and 205 old_history_snip. Checks with rung
none are not counted as compression. This does not prove semantic losslessness.
Measured known-call mean input lengths were 6,156.97 / 4,390.83 tokens;
maximum 8,730 / 8,076. Role prompts, permissions, stage reset and memory are
bundled mechanisms, so no separate agent-count/context/Auditor causal claim is made.

## 6. Resources, amendments and reproducibility

Formal measured input/output = 2,536,057 / 95,874; formal known total 2,631,931,
plus 33,880 retained unknown reservations = **2,665,811** accounted tokens.
Including compatibility gives **2,783,674 / 6,200,000**. There were 476 formal
requests (473 measured), or 530 including compatibility. Reported reasoning was
0 for measured calls; cache reads 453,709 formal tokens; cache creation unknown.
Known-call list-price estimate is CNY 2.460712 formal, CNY 2.583057 including
compatibility. These are not actual package deductions or cash invoices.

| Role | Calls | Known input | Known output | Unknown reserve | Accounted total |
|---|---:|---:|---:|---:|---:|
| single | 261 | 1,600,811 | 55,396 | 13,262 | 1,669,469 |
| planner | 53 | 312,016 | 19,733 | 0 | 331,749 |
| executor | 42 | 57,519 | 1,599 | 0 | 59,118 |
| auditor | 120 | 565,711 | 19,146 | 20,618 | 605,475 |

Audit accounts for 60.77% of Multi accounted tokens; this is overhead and an
optimization target, not proof it should be removed. Sum of formal run wall
times is 4,980.31 seconds, not study calendar duration: user-review pauses and
the interruption between first-pair members are excluded from per-run timers.
Client request times were 1,994.31 / 1,380.36 seconds; recorded Docker execution
644.54 / 673.78 seconds. Registered pipeline.fit totals were 14.19 / 11.82
seconds and omit import/loading/transform/container overhead. Peak recorded worker
RSS was 218,052 / 198,984 KiB, below the 2GB limits.

The [credential incident](edma5/formal-interruption.md) and
[standing accounting amendment](edma5/standing-policy-note.md) are explicit
protocol history. No cell was rerun, no failed result replaced, no model switched,
and **no OS proxy/network settings changed**. The three connection errors are
not proven provider-server or proxy defects. Readiness diagnostics sent no key
and invoked no model. All subsequent requests after the third incident returned
usage. No Kaggle upload, upstream issue or PR was created.

The complete private archives include data/splits/models and the unchanged worker
image locally; public extracts omit raw inputs, labels and serialized models.
Use [commands](../docs/edma5-usage.md) with the recorded image and private archives
for deterministic reproduction. Full LLM repeats remain stochastic, distinct
from the 27/27 training-metric reproductions. Rebuilding from a mutable image tag
alone does not establish the recorded image identity.

## 7. Limits and next research

Five selected tasks, three repeats per group, one mutable service alias and fixed
splits give limited exploratory evidence. Completed Kaggle tasks may be in
pretraining. Three infrastructure failures cause missing quality results;
successful-only averages are potentially selected. The first-pair interruption,
one credential-lifecycle fix and later accounting amendment limit a claim of
perfectly identical operational conditions. All are retained and disclosed.
Shared trusted split/feature restrictions cannot be credited to independent
auditing. No standalone semantic-audit ground truth or new confirmatory audit
benchmark was run. No p-values or broad generalization claims are justified.

Next: repair audit-evidence recovery without retraining; evaluate the false-alarm
case with held-out audit materials; then ablate stage reset versus role separation
using matched scientific proposal policies. These are recommendations, not
changes applied during this evaluation or manufactured upstream issues.

## Appendix: every independent run

| Run | Accepted / admitted | Validation | Holdout | Accounted tokens | Wall s | Delivery |
|---|---:|---:|---:|---:|---:|---|
| T1-r1-single | 3/3 | 375.1621 | 360.2936 | 90,871 | 167.19 | PASS |
| T1-r1-multi | 3/3 | 370.5871 | 356.0019 | 58,145 | 144.02 | PASS |
| T2-r1-single | 1/2 | 0.6671 | 0.6473 | 131,893 | 325.62 | PASS |
| T2-r1-multi | 3/3 | 0.6631 | 0.6307 | 62,989 | 231.98 | PASS |
| T3-r1-single | 2/2 | 0.8173 | 0.8453 | 188,321 | 270.02 | PASS |
| T3-r1-multi | 3/3 | 0.8526 | 0.8889 | 63,048 | 152.59 | PASS |
| T4-r1-single | 3/3 | 10.3064 | 7.7357 | 103,405 | 164.96 | PASS |
| T4-r1-multi | 0/1 | NA | NA | 17,339 | 25.03 | FAIL |
| T5-r1-single | 0/0 | NA | NA | 13,262 | 16.54 | FAIL |
| T5-r1-multi | 1/2 | 142.8311 | NA | 36,225 | 97.65 | FAIL |
| T1-r2-multi | 3/3 | 386.0753 | 371.3005 | 79,877 | 189.52 | PASS |
| T1-r2-single | 3/3 | 369.4809 | 352.1960 | 105,102 | 206.15 | PASS |
| T2-r2-multi | 3/3 | 0.6671 | 0.6473 | 100,232 | 218.56 | PASS |
| T2-r2-single | 3/3 | 0.6671 | 0.6473 | 119,478 | 266.66 | PASS |
| T3-r2-multi | 3/3 | 0.8175 | 0.8448 | 88,932 | 159.20 | PASS |
| T3-r2-single | 3/3 | 0.9057 | 0.9257 | 108,573 | 168.43 | PASS |
| T4-r2-multi | 3/3 | 10.2832 | 7.8376 | 73,690 | 162.74 | PASS |
| T4-r2-single | 3/3 | 10.4264 | 7.9753 | 99,717 | 205.48 | PASS |
| T5-r2-multi | 2/2 | 142.8157 | 143.0032 | 70,354 | 165.65 | PASS |
| T5-r2-single | 1/2 | 142.6262 | 142.7537 | 154,602 | 194.95 | PASS |
| T1-r3-single | 3/3 | 370.4883 | 352.7490 | 91,205 | 149.45 | PASS |
| T1-r3-multi | 1/1 | 387.2788 | 371.1555 | 67,965 | 89.87 | PASS |
| T2-r3-multi | 3/3 | 0.6730 | 0.5809 | 67,023 | 173.42 | PASS |
| T2-r3-single | 3/3 | 0.6701 | 0.6432 | 110,840 | 184.57 | PASS |
| T3-r3-single | 3/3 | 0.9020 | 0.9141 | 109,083 | 143.81 | PASS |
| T3-r3-multi | 3/3 | 0.8991 | 0.9135 | 61,158 | 124.94 | PASS |
| T4-r3-single | 3/3 | 10.2729 | 7.9160 | 124,373 | 175.98 | PASS |
| T4-r3-multi | 2/2 | 10.2649 | 8.0098 | 65,764 | 110.28 | PASS |
| T5-r3-multi | 3/3 | 139.6012 | 140.9129 | 83,601 | 149.53 | PASS |
| T5-r3-single | 3/3 | 81.2716 | 90.9337 | 118,744 | 145.51 | PASS |

Post-hoc supplement: [infrastructure replacements and sensitivity analysis](edma5-infrastructure-replacement.md).
