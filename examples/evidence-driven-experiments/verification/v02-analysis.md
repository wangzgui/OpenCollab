# EDMA V0.2 implementation and development-task revalidation

Recorded on December 2, 2026. Starting application revision:
`13c86ce2e75afd48af30f393a5c1c06e9e81c138`. Frozen r3 implementation:
`9c010964`. Framework core remains unchanged at
`0d041faca476124d27f9e1d8ce9090decbfc166b` (0.9.6).
[中文报告](v02-analysis.zh-CN.md).

## What was implemented

The application retains a Python Workflow, a persistent scientific role in
Single, and separate Planner/Executor/Auditor sessions in Multi. Standard
experiments use a versioned, trusted pipeline builder; optional custom source
remains constrained by the same Runner and Validator. Executor still selects
implementations, diagnoses failures and performs controlled corrections.

| Observed V0.1 problem or requested capability | V0.2 implementation | Evidence |
|---|---|---|
| Filename, dictionary access and unsupported imports | AST diagnostics and explicit source contract before training | `test_recorded_pilot_contract_errors`; real Multi r3 preflight rejections |
| Repeated sklearn boilerplate | Optional-source `run_candidate` defaults to the archived standard pipeline | Real Single r3, all three candidates |
| Missing validation citation caused failed acceptance | Frozen-artifact evidence repair; explicit current-artifact review mapping | Offline no-retraining regression; initial Single e002 actual evidence repair |
| Scientific rejection mixed with code repair | Typed failures; scientific disagreement closes the hypothesis, requiring a new card | Scientific-rejection and ablation regressions |
| Budget used without reserving completion | Lifecycle admission, native request estimates, audit/recovery and final-compute reservation | Admission boundary and audit-reserve tests |
| Long repeated context | Structured external memory, compact results, native history trigger, live state after shaping | Single r3: one session, three accepted experiments, retained shaping observations |
| Unsupported history provenance | Registered prior cards/code/analysis accepted as evidence | Provenance regression and retained earlier failed proposals |
| Unproven semantic audit quality | Eleven authored cases, three normal controls, blinded real SDK assessment | Two complete benchmark runs, unchanged authored truth |
| Limited model families | HGB, LightGBM, CatBoost, XGBoost CPU plus previous families | Eight real Docker model/kind cases |
| Limited feature engineering | Eight bounded training-fitted recipes with stored state and hypothesis reasons | Booster/feature tests and archived worker metadata |
| Limited EDA/error diagnosis | Computed target associations, redundancy, drift, imbalance, subgroup/class/residual errors and complementarity | Data Profile and validation artifacts |
| Only random validation | Time/group splits, K-Fold/Stratified K-Fold with fresh fit per fold | Split-isolation and real Docker CV tests |
| Final delivery | Probability/label adapter, more metrics, optional final refit after frozen holdout evaluation | Submission regressions and real Docker final-refit test |

See [architecture and module map](../docs/v02-architecture.md),
[change log](../CHANGELOG.md), and [framework investigation](../docs/v02-framework-investigation.md).
No framework issue or upstream PR was created: current evidence establishes EDMA
application defects and model/protocol failures, not a framework implementation defect.

## Frozen r3 comparison

This is one run per mode on an already-used development task, not an independent
generalization evaluation. Train/test sizes are 20,758/13,840. The same stratified
60/20/20 split, seed 42, GLM-4.5-Air with thinking disabled and temperature zero,
200K total token ceiling, 32K stage ceiling, three experiments, one code repair,
one evidence repair, failure bounds, 900-second wall limit, 120-second execution
limit, 1 CPU, 2 GB memory and pinned Docker image apply to both modes. Single's
overall session allowance and Multi's per-stage allowance remain organizational
differences. Both receive the same tools, template, external memory and Validator.

The application source digest, input hashes, image ID, actual package versions
and split identity match in [the frozen manifest](v02/pilot-freeze-r3.json).
The script checks those controls before making a request.

| Metric | Single-Compressed | Multi |
|---|---:|---:|
| Valid experiments / planned cards | 3 / 3 | 1 / 2 |
| Complete deliverable accepted | Yes | Yes |
| Search stop | Experiment limit | Planning rejection limit |
| Best validation accuracy | 89.4750% | 61.1031% |
| Final holdout accuracy | 90.7755% | 62.2351% |
| External/submission validation | Pass, 13,840 rows | Pass, 13,840 rows |
| Independent validation reproduction | Exact match | Exact match |
| Input tokens | 91,447 | 110,335 |
| Output tokens | 2,948 | 2,898 |
| Total tokens | 94,395 | 113,233 |
| Physical model calls | 14 | 18 |
| Scientific sessions | 1 | 8 |
| Wall time | 152.46 s | 127.34 s |
| Completed search training time | 5.37 s | 0.19 s |
| Completed final training time | 6.59 s | 0.34 s |
| Listed-price estimate from reported usage | CNY 0.05879 | CNY 0.05133 |

Reasoning and cache-creation token counts were not reported; they are unknown,
not zero. Reported cache-read tokens were 48,574 and 81,435 respectively (the raw
comparison is authoritative). Model alias identity is recorded but does not pin
an immutable serving revision. Price estimates use the documented pricing
configuration, including reported cache usage; they are not cash invoices.

Single accepted Dummy (19.4846%), full-feature Linear (85.8863%), and full-feature
HGB (89.4750%) on validation. It did not receive holdout results during planning.
HGB was selected and frozen before final evaluation. Reproduction reran its
source/card in the recorded image and matched 89.4750% exactly.

Multi established a valid Linear reference using only Weight and Age. Its next
Random Forest candidate submitted a filename, then custom source importing
NumPy. Both failed before training; the one code repair did not succeed. The
Planner subsequently repeated a previously attempted configuration twice. The
Controller stopped at the configured planning failure limit and finalized the
earlier accepted reference. Reproduction matched its 61.1031% validation score.
The complete-deliverable flag describes valid artifacts, not successful completion
of the intended scientific search or a useful competition score.

Multi spent 96,838 tokens in planning, 4,472 in execution and 11,923 in independent
audit. This run illustrates that fresh role sessions do not automatically save
tokens. Single's measured native shaping includes old-history removal and
model-backed compaction; for example 8,998 estimated context tokens became 5,982.
These are request-context estimates, not cumulative billed tokens. The raw
per-call source sizes and observations are in [metrics](v02/metrics.json).

Both modes had the same authorized resources but made different feature/model
choices. Multiple modules changed since V0.1. Neither agent count nor compression
alone explains the performance difference. No statistical significance is claimed.

## Retained development cohorts and failures

| Run | Outcome | Reported or conservatively reserved tokens |
|---|---|---:|
| Initial audit benchmark | 2 abstentions; diagnosis limitations | 6,205 |
| Updated audit rubric | No abstentions; diagnosis still weak | 9,512 |
| First compressed Single smoke | Accepted candidate; later admission stop | 54,605 |
| Reserved Single smoke | Two accepted consecutive experiments | 91,243 |
| Initial pilot Single | One accepted candidate; provenance rejections and budget stop | 194,621 |
| Initial pilot Multi | Provider failure before training; one request has unknown usage | 16,086 |
| r2 Single | One accepted Dummy; prose stop instead of next experiment | 62,334 |
| r2 Multi | Public evidence reads incorrectly denied; planning stage exhausted | 20,890 |
| r3 Single | Three accepted; complete delivery | 94,395 |
| r3 Multi | One accepted; contract and duplicate-plan failures; valid final artifacts | 113,233 |

Earlier records are not overwritten. The r2 permission bug was fixed in the
shared application. Live continuation uses public `BudgetDecision.final_prompt`,
without introducing a second Single role or restarting its session. Stage caps
were increased for both groups before freezing r3, keeping total caps unchanged.
The r3 Multi failures remain unresolved model/interface limitations. We did not
rerun until Multi won or relax the source/acceptance policy.

## Scientific audit results

| Metric, 11 explicitly synthetic cases | Original rubric | Updated rubric |
|---|---:|---:|
| True positives / false positives | 7 / 0 | 8 / 0 |
| Recall | 87.5% | 100% |
| Normal-case false alarm rate | 0% | 0% |
| Abstentions | 2 | 0 |
| Strict required evidence coverage | 0 / 11 | 9 / 11 |
| Exact diagnosis category | 5 / 11 | 4 / 11 |
| Exact remedy action | 5 / 11 | 6 / 11 |

Authored truth is excluded from model input, and both full answer sets are kept.
Exact category/action matching is narrow: some explanations identify the problem
while selecting a neighboring category. Conversely correct rejection alone does
not establish a useful diagnosis or repair. The second run is a development check
after checklist changes, not an independent confirmatory benchmark. End-to-end
scientific repair benefit is not yet measured. Actual evidence repair without
retraining and rejection of scientific errors are separate software/trace evidence.

## Resource accounting

V0.2's explicit authorization is 1,200,000 tokens, including prior usage and
reservations. There were 123 physical calls: 122 supplied usage and one did not.
Reported usage totals **652,212** tokens. Keeping the unknown request's full
10,912-token reservation gives **663,124 charged-or-reserved tokens**, leaving
536,876 authorized tokens unused. V0.1's 236,125 historical tokens are separate.
The known-usage listed-price estimate across V0.2 is CNY 0.36415408; an unknown
request cost and actual cash charges remain unknown.

The authenticated package observation reported 11,397,273 Air tokens and expiry
December 4, 2026 at 17:14:40 China time. Its aggregate unexplained difference was
5,242 tokens. We do not attribute that number to a particular request or invent
input/output splits. The master ledger marks one request `bounded_unknown`,
retains its full reservation and records the observation. Original failed-run
snapshots still show their original unreconciled state. No pending or unbounded
unreconciled request remains in the final master ledger.

## Verification, evidence and remaining boundaries

The pre-continuation complete suite passed 91 tests; continuation/public-access
changes passed 24 targeted tests. The final frozen-version full suite passed
**92 tests in 310.18 seconds, with no skips or failures**, recorded in
`v02/tests/v02-frozen-r3.xml`. Earlier failed development test records are retained
in [the test index](v02/tests/index.json), separately from model failures. Root
Ruff, four import contracts, dependency hygiene and framework pin checks passed.
The historical upstream full-suite timing failure remains documented in the
original verification README; the entire upstream suite is not claimed green.

[Raw public extracts](live-v02/index.json) include cards, source, failures,
predictions, audits, native traces, usage, reproduction and comparisons. Each
`PUBLICATION.json` records exact original byte counts and hashes; large files use
ordered lossless parts. The complete private repositories, including frozen data
and serialized models, remain under the local `runs/v02/` archive. Public extracts
are deliberately not complete rerunnable repositories: obtain the permitted CSVs
and keep the recorded image to reproduce. Raw datasets and credentials are excluded.

Docker isolation remains network-disabled, read-only for inputs, isolated for
outputs, resource-limited and credential-free. Kernel isolation and static Python
checks are not proofs against every exploit or semantic leakage path. The engine
does not provide a swap cap. Auditors cannot override failed deterministic checks.

Current limitations include occasional voluntary custom-source misuse, premature
model completion, repeated invalid hypotheses, imperfect semantic audit labels,
first-fold-only CV subgroup/complementarity diagnostics, common one-hot category
handling rather than native CatBoost categories, and no automatic crash resume.
Target encoding, hidden parameter searches and automatic ensembles are not offered.
Bounded parameter comparisons can use explicit experiment cards. Stronger custom
implementation selection, isolated compression/role ablations, new unseen tasks
and at least three independent repetitions per key comparison are the next
research steps. No Kaggle submission, upstream issue or upstream PR was made.
