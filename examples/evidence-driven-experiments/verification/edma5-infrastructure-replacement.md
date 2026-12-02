# EDMA-5 infrastructure replacement and sensitivity analysis

Three corrected replacements delivered successfully, completing nine accepted experiments. All three selected schemes passed independent deterministic training reproduction. The post-hoc adjusted view now contains three predictions per task and organization.

[Original report](edma5-evaluation.md) · [Original 30-cell records](edma5/final-results/results.csv) ·
[Adjusted 30-cell records](edma5-infrastructure-replacement/analysis/B-infrastructure-adjusted/results.csv) ·
[All 36 operational records](edma5-infrastructure-replacement/analysis/C-full-operational/results.csv) ·
[Evidence index](edma5-infrastructure-replacement/evidence-index.json) ·
[Supplemental manifests](edma5-infrastructure-replacement/manifests/) ·
[Reproduction and execution commands](../docs/edma5-infrastructure-replacement.md).

## Scope, incident and preservation

The original 30-cell evaluation remains the primary end-to-end reliability evidence: 27 deliveries, three Provider connection failures, 73 accepted experiments. No original cell was overwritten or rerun under its original identity. The original manifests, tables, ledger prefix and 5,096 private archive files remain byte-identical. The original report only gains a link to this supplement.

The first replacement launch encountered a **new host-harness defect introduced during this task**: a funding facade exposed the incremental 600K cap to SafeTransport, which subtracts cumulative historical usage. Each of the three new Workflows stopped before its first model request with `insufficient_input_and_output_headroom`. They used zero new tokens and performed no training. These are application harness startup failures, not GLM failures or evidence of an OpenCollab core bug. The first ten offline tests had bypassed this transport admission path and did not catch it.

The corrected harness validates the dedicated package against 600K while passing the actual unchanged 6.2M cumulative ledger to the native transport and unchanged scientific Workflow. Its atomic replacement subcap remains 600K. A new SDK/MockTransport regression exercises the previously missed admission path with 2,783,674 historical tokens; the provider plus replacement target passed 28 tests. The user explicitly authorized three additional corrected IDs, once each, and preservation of **all 36 records**. No additional overall token authorization was granted.

The code changes are benchmark orchestration and offline analysis only. The application `src/edma` digest remains `17d788f18f0df70e184518407087eca84037a45dfb3495889d4c0818a997f4ab`; OpenCollab remains `0d041faca476124d27f9e1d8ce9090decbfc166b`. GLM-4.6V, temperature=0, thinking disabled, prompts, tools, role organization, frozen data/splits/seed, exact worker image, Validator, 200K/run, 32K/stage and execution/recovery limits are unchanged. Corrected runs used fresh Sessions, directories and memory; no original histories or Holdout results were supplied to Agents. No network/proxy settings were modified.

## Corrected replacements and reproduction

| Corrected run | Valid experiments | Validation MAE | Holdout MAE | Tokens | Calls | Reproduced |
|---|---:|---:|---:|---:|---:|---|
| T4-r1-multi-infra-replacement-corrected | 3 | 10.360437 | 7.731444 | 61,757 | 13 | yes |
| T5-r1-single-infra-replacement-corrected | 3 | 117.505877 | 126.583413 | 120,618 | 17 | yes |
| T5-r1-multi-infra-replacement-corrected | 3 | 142.623879 | 142.757360 | 61,956 | 15 | yes |

The reproductions rerun the selected frozen candidate and validation training, comparing its metric exactly. This is deterministic training reproduction, not another LLM repeat or an independent resampling of the final Holdout. All source, data, split and image identities are retained. New calls ended after these three runs.

## A: Original evaluation

| Task / metric | Single mean ± sample SD (n) | Multi mean ± sample SD (n) |
|---|---:|---:|
| T1 / MAE ↓ | 355.0796 ± 4.5240 (3) | 366.1527 ± 8.7911 (3) |
| T2 / Accuracy ↑ | 0.6459 ± 0.0024 (3) | 0.6196 ± 0.0346 (3) |
| T3 / ROC AUC ↑ | 0.8950 ± 0.0435 (3) | 0.8824 ± 0.0348 (3) |
| T4 / MAE ↓ | 7.8757 ± 0.1248 (3) | 7.9237 ± 0.1218 (2) |
| T5 / MAE ↓ | 116.8437 ± 36.6423 (2) | 141.9580 ± 1.4781 (2) |

Original reliability remains 27/30; the 33,880-token unknown reservations remain in original and full operational costs. Among 13 jointly successful original repeat pairs: Single 9 wins, Multi 3, one tie; two pairs lack predictions. Available-case means favor Single on five tasks, but coverage differs for T4/T5. This original observation is not overwritten.

## B: Infrastructure-adjusted evaluation

| Task / metric | Single mean ± sample SD (n) | Multi mean ± sample SD (n) |
|---|---:|---:|
| T1 / MAE ↓ | 355.0796 ± 4.5240 (3) | 366.1527 ± 8.7911 (3) |
| T2 / Accuracy ↑ | 0.6459 ± 0.0024 (3) | 0.6196 ± 0.0346 (3) |
| T3 / ROC AUC ↑ | 0.8950 ± 0.0435 (3) | 0.8824 ± 0.0348 (3) |
| T4 / MAE ↓ | 7.8757 ± 0.1248 (3) | 7.8596 ± 0.1405 (3) |
| T5 / MAE ↓ | 120.0903 ± 26.5132 (3) | 142.2245 ± 1.1425 (3) |

The adjusted view uses 27 original delivered cells and three corrected replacements, with actual replacement IDs retained. All 30 adjusted cells delivered; this post-hoc conditional delivery count **does not replace** original end-to-end reliability. Single has better mean Holdout scores on T1/T2/T3/T5; Multi has a slightly better T4 mean. All 15 pairs are evaluable: Single 10 wins, Multi 4, one tie. Three repeats per task remain a very small sample.

## C: Full operational cost and completion

| View | Organization | Delivery | Valid / opportunities | Accepted / admitted | Full searches | Tokens | Wall seconds | Tokens / valid |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | single | 14/15 | 37/45 | 37/39 | 11/15 | 1,669,469 | 2785.33 | 45120.78 |
| A | multi | 13/15 | 36/45 | 36/38 | 10/15 | 996,342 | 2194.97 | 27676.17 |
| B | single | 15/15 | 40/45 | 40/42 | 12/15 | 1,776,825 | 2908.77 | 44420.62 |
| B | multi | 15/15 | 41/45 | 41/41 | 12/15 | 1,066,491 | 2302.42 | 26011.98 |
| C | single | 15/17 | 40/51 | 40/42 | 12/17 | 1,790,087 | 2926.08 | 44752.18 |
| C | multi | 15/19 | 42/57 | 42/44 | 12/19 | 1,120,055 | 2426.93 | 26667.98 |

C contains the original 30, three zero-request startup failures and three corrected runs: 36 records, 30 delivered, 82 accepted experiments, 24 full searches. Thirty-three records made model requests. Its 108 experiment opportunities describe all recorded launches; they are not 108 independent scientific hypotheses. B has 81 accepted experiments; C additionally retains the accepted experiment from the original failed T5 Multi. Cost C retains every failed request, unknown reservation, partial experiment and startup duration. B excludes replaced operational costs only for its clearly labeled adjusted comparison.

## Six sensitivity questions

1. **Token efficiency persists descriptively:** Multi uses 40.32% fewer accounted tokens in A, 39.98% in B, and 37.43% in C. Workload and delivered experiment counts still matter; this is not an isolated role-count effect.
2. **Single's predictive advantage becomes four tasks, not five.** The adjusted paired tally is 10/4/1, but five tasks are the units of task diversity. Neither tally establishes statistical significance or universal superiority.
3. **T4 reverses the available-case mean:** Single 7.875696 versus Multi 7.859644 MAE after replacement, a 0.016052 difference much smaller than the observed SDs (0.124778 and 0.140499). The new Multi score is 7.731444. The original report already disclosed a tiny reversal under successful-pair matching. This task does not support a stable organization winner.
4. **T5 remains variable for Single:** its sample SD changes from 36.642277 (n=2) to 26.513187 (n=3), versus Multi 1.478097 to 1.142525. Single's adjusted mean MAE is 120.090256 versus 142.224470. Lower observed SD after one replacement is not proof of improved population stability.
5. **Accepted experiment completion flips narrowly:** A has Single 37/45 versus Multi 36/45 opportunities; B has 40/45 versus 41/45. Both adjusted groups finish all three opportunities in 12/15 cells. Acceptance is 40/42 and 41/41, which uses admitted cards rather than planned opportunities as denominator.
6. **Context and audit observations remain qualified:** the persistent Single still exhibits length-changing shaping events; fresh Multi stage Sessions still reduce accumulation but incur handoffs and audit costs. All three corrected runs have structurally complete evidence and legal citation IDs. These proxies do not establish semantic correctness, as the case below demonstrates. No Auditor ablation or new controlled audit benchmark was performed.

| View | Mode | Sessions | Native shaping checks | Length-changing events | Code repairs | Evidence repairs | Identical validated retraining |
|---|---|---:|---:|---:|---:|---:|---:|
| A | single | 15 | 353 | 313 | 0 | 12 | 0 |
| A | multi | 135 | 42 | 0 | 4 | 0 | 4 |
| B | single | 15 | 370 | 328 | 0 | 13 | 0 |
| B | multi | 142 | 45 | 0 | 4 | 0 | 4 |
| C | single | 17 | 372 | 328 | 0 | 13 | 0 |
| C | multi | 157 | 48 | 0 | 4 | 0 | 4 |

Shaping lengths are native estimates; exact duplicate tool-result characters are a separate proxy in raw rows, not semantic redundant tokens. Role usage, request lengths, failures, recovery denominators, CPU/RSS, fold/auxiliary metrics and subgroup errors are retained in the analysis files. Training time means registered `pipeline.fit` time, not total Docker runtime.

## Task cases and trustworthiness

T1/T2/T3 were not rerun. Their original paths, failures, scores and interpretations remain unchanged: normal iterative experimentation, grouped small-sample CV, and imbalanced probability metrics respectively. Their auxiliary metrics remain available; the original T3 high-AUC/zero-native-label-recall case is not erased.

**T4:** the corrected Multi tests a jitter-feature ablation (validation MAE 10.360437), a five-feature HistGradientBoosting variant (14.403562), and a PPE/age ratio with the linear model (10.586821). The first candidate is selected, with Holdout MAE 7.731444. The boosting comparison changes both family and feature subset, so it cannot isolate the model-family contribution. The candidate sequence also lacks an Agent-executed full-feature linear control for the initial ablation hypothesis. Audit PASS supports code/configuration and computed results; it does not establish that removing collinear features caused a generalization benefit. Group isolation remains shared Controller enforcement.

**T5:** corrected Single starts with linear MAE 142.626192, removes four features (160.818107), then uses polynomial degree 2 (117.505877), which is selected. Holdout MAE is 126.583413. Corrected Multi explores temperature difference, humidity log and windspeed log, with validation MAEs 142.623879, 142.639297 and 142.755124; its first candidate is selected. These are three completed experiments, not evidence that all hypotheses were productive. The Single card's prose says it removes one feature from each correlated pair, but its actual feature list removes both members of both pairs; degree-2 preprocessing expands all numeric columns, beyond the subset named in its hypothesis.

**A directly checkable self-review inconsistency:** corrected Single's accepted `e002.a0.audit.json` claims a baseline/ablation change of 115.6→116.2, while deterministic validation is 142.626192→160.818107. Its accepted `e003.a0.audit.json` claims polynomial MAE 104.5 and ablation MAE 103.8, contradicting 117.505877 and 160.818107, and reverses their relative quality. The Controller still selects e003 from trusted metrics; reported final numeric performance is not taken from these audit claims. Legal evidence IDs and coverage=1 do not mean the cited evidence supports the claim. See [assistant-inspected case annotations](edma5-infrastructure-replacement/semantic-audit-case-review.json) and the exact cited artifacts in the [evidence index](edma5-infrastructure-replacement/evidence-index.json). These are case observations, not a population detection rate or proof that independence caused better review. Accepted/valid counts retain the frozen software protocol; offline case inspection does not retroactively change acceptance labels or certify every scientific sentence. These checks were performed by the coding assistant against archived artifacts; there is no independent human annotation.

## Funding, tests and limitations

New usage: 45 measured calls, 234,963 input + 9,368 output = 244,331 tokens; no new unknown usage. Cumulative study including compatibility: 2,994,125 measured + 33,880 retained unknown = **3,028,005**, below 6.2M. Formal-plus-replacement operational cost is 2,910,142; compatibility remains 117,863. Known list-price estimates are CNY 0.2450734 new and 2.8281302 cumulative, not confirmed cash invoices.

Before execution the authenticated console showed 5,249,263 dedicated GLM-4.6V tokens, expiring December 4, 2026 17:14:40 UTC+08; generic balance was zero and cash balance zero. No cash-disable switch was observed, so a hard platform spending lock is not claimed. Funding admission relied on verified dedicated coverage, the 600K subcap, expiry enforcement, no model/package fallback and no cash authorization. A post-run browser check timed out; no unverified balance or per-run package deduction is invented. The arithmetic remaining estimate is not a fresh console observation.

The complete enabled Docker/boosting/native-framework regression passed **123 tests, zero skipped**. All 5,096 original private files and the first 530 ledger requests were verified unchanged. Credentials and private data/models are excluded from public extracts. The exact executed harness source is archived separately because subsequent style-only formatting changed its bytes.

The replacement rule was chosen after viewing original results; the additional corrected authorization followed a harness failure. Treat B as sensitivity analysis, not preregistered confirmation. Model aliases can change server weights, dates/load differ, data contamination remains possible, fixed splits do not establish cross-split robustness, and shared Controller enforcement cannot be credited to independent audit. There was no V0.3 optimization, solution-notebook access, new model, Kaggle submission, upstream issue or PR.
