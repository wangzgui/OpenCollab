# Independent Auditor ablation — EDMA

4 December 2026, Asia/Shanghai. [Detailed Chinese report](report.zh-CN.md).

## Design and execution

Thirty NEW formal runs compared Full Multi (Planner, Executor, independent LLM
Auditor) against No-Audit Multi (Planner, Executor, deterministic-only acceptance).
The Controller, restricted Docker Runner and Validator remained present in both.
There was no substitute self-review. Each of five original EDMA-5 tasks had three
independent runs per group, fresh sessions, directories and memory, in a frozen
interleaved order. No failed scientific cell was replayed.

Historical Full results were not reused: their shared 200K budget was materially
different from the newly authorized common 100K ceiling, with non-transferable
60K research and 40K audit envelopes. No-Audit could not spend its unused audit
capacity. Planner/Executor prompts, data, splits, image, tools and scientific
acceptance rules were not tuned during formal execution.

Runtime framework: `0d041faca476124d27f9e1d8ce9090decbfc166b`; all 247 tracked
package files in the imported isolated checkout matched the Git tree. Scientific
application revision: `0a9a3a459695df4a0420b9b9caecef118fded357`. The later C1
patch was not used. Both groups used GLM-4.6V, official BigModel Chat Completions,
temperature 0, thinking disabled, 32K stage caps, three experiment opportunities,
the original repair/step/deadline rules, one CPU and 2 GB, and the same image.

See the [protocol](../../docs/auditor-ablation-protocol.md),
[frozen manifest](manifests/protocol-frozen.json),
[historical comparability](manifests/historical-comparability.json), and
[commands](commands.md).

## Results

| Measure | Full | No-Audit |
|---|---:|---:|
| Final deliveries | 12/15 | 13/15 |
| Native accepted experiments / opportunities | 26/45 | 41/45 |
| Native acceptance / planned experiments | 26/33 | 41/41 |
| Common Validator-passed experiments / opportunities | 33/45 | 41/45 |
| Completed searches | 8/15 | 13/15 |
| Eligible training reproductions | 12/12 | 13/13 |
| Accounted Tokens, including unknown reservations | 844,523 | 339,058 |
| Unknown reservation within that total | 11,377 | 22,761 |
| Model requests | 189 | 86 |
| Controller wall seconds | 1,781.24 | 1,451.80 |
| Outer elapsed filesystem-clock proxy, seconds | 1,830.30 | 1,499.91 |
| Tokens / native accepted experiment | 32,481.65 | 8,269.71 |
| Tokens / common Validator-passed experiment | 25,591.61 | 8,269.71 |

Native acceptance is treatment-dependent, not common scientific ground truth.
The supplementary common-Validator denominator was clarified during analysis,
not presented as a preregistered primary endpoint. Controller wall time omits
some adapter/finalization work; the separate outer measure uses the original
once-written terminal file's mtime minus its started UTC, not a precise new
monotonic-clock instrumentation.

| Task / metric | Full Holdout mean ± sample SD (valid n) | No-Audit (valid n) |
|---|---:|---:|
| T1 blueberry / MAE ↓ | 371.5504 ± 0.5584 (2) | 371.0670 ± 0.1533 (3) |
| T2 horses / accuracy ↑ | 0.62656 ± 0.01760 (2) | 0.64454 ± 0.00479 (3) |
| T3 failures / AUC ↑ | 0.85914 ± 0.02574 (3) | 0.88439 ± 0.00145 (3) |
| T4 Parkinson's / MAE ↓ | 7.90389 ± 0.15301 (3) | 7.95608 ± 0.01965 (3) |
| T5 bikes / MAE ↓ | 141.8333 ± 1.3017 (2) | 142.7537, SD undefined (1) |

Eleven pairs had two valid predictions: Full won three, No-Audit six, two tied;
four pairs were incomplete. Metrics are never averaged across different tasks.
Missing predictions are not imputed as zero. All runs, including failures, remain
in resource and delivery statistics. T5 performance evidence is particularly weak.

## Audit evidence and limitations

Direct Auditor cost was 98 requests, 470,099 Tokens and 456.16 API-request seconds.
Of 41 recorded audit dispositions, 26 were PASS and 15 were Controller fallbacks
for missing valid assessments, not detected scientific defects. Nine identical
input/code/card re-executions followed already passed Validator attempts, costing
about 112 Runner seconds. No evidence-backed substantive scientific repair was
observed. These missing submissions are not classified as false-positive science
rejections.

Code/artifact checks confirmed three Full-case problems: `missing(age)` was
incorrectly affirmed as an `age >= 71` indicator; a worse MAE was described as an
improvement over its parent; validation was called Holdout. The first two affected
unselected experiments; the third is wording error, not proof of leakage. A
No-Audit missingness proposal also added a constant feature, an uninformative
experiment rather than automatically invalid science. See
[executable checks](../../benchmarks/auditor_ablation_case_checks.py) and
[case evidence](analysis/case-forensics.json). These examples are not an exhaustive
defect inventory or comparable group error-rate denominator.

Uniform deterministic review covered all 30 runs; the 25 deliveries passed saved
prediction alignment, recomputed Holdout metrics and fresh training/CV metric
reproduction. This does not mean that the whole LLM process was reproduced or
every final model file rebuilt byte-for-byte.

The additional fresh-session, partially blinded semantic review attempted all
30 cases under a common 3,333-Token/768-output limit. Only nine submitted valid
assessments (Full six, No-Audit three), all PASS. Eleven outputs truncated and ten
failed input/subsequent-call budget admission; six cases made no API request.
The 24 real requests used 41,736 Tokens. Workflow completion was not mistaken for
valid review. No review was replayed to obtain a better result. This unequal
coverage cannot support scientific precision, recall, false-positive or escape
rates. Investigator case coding is not a blinded human expert panel; same-model
agreement is not ground truth. No review finding was fed back to the study.

## Resources and verification

| Phase | Accounted Tokens | Unknown reserved |
|---|---:|---:|
| Smoke | 42,421 | 8,806 |
| Formal | 1,183,581 | 34,138 |
| Post-hoc semantic review | 41,736 | 0 |
| New total | **1,267,738 / 3,150,000** | 42,944 |

The historical EDMA-5 ledger remains unchanged at 3,028,005; cumulative accounting
is 4,295,743 / 6,200,000, including 76,824 unknown reservations. Known-usage list
price estimates sum to approximately CNY 1.18173, excluding unreported requests.
Actual package deductions and a cash invoice remain unknown. Verified initial
dedicated balance was 5,004,932, expiring at 17:14:40 Beijing time on this date.
Requests ended before expiry. No package/model fallback or network/proxy change
was made; no API credential is published.

The 129-case complete application regression passed with no skips, followed by
two ledger and seven post-hoc cases: 138 distinct cases covered in batches, not
138 cases in one full-suite invocation. Overlapping focused runs are not added
again. An intermediate post-hoc import failure is retained and was corrected
without installing a dependency. Whole-repository Ruff, four architecture
contracts and deptry passed. No complete OpenCollab pytest rerun or new C1
merge-readiness claim is made. See [verification scope](test-report.md).

## Interpretation

No-Audit used 59.85% fewer accounted Tokens and completed more opportunities.
This implementation did not demonstrate confirmed scientific correction benefits
from continuous independent auditing. Full had better effective mean scores on
two tasks, which cannot be attributed to semantic audit alone. Seventy of 74
planned cards and all 25 selected final programs were Linear; the other four
cards used HistGradientBoosting. Strong deterministic constraints, small samples,
fixed splits, provider failures, alias drift, possible pretraining contamination,
unblinded participants and incomplete semantic review limit generalization.
Investigator code checks had full trusted Worker source and original statistics,
unlike the compact semantic packets; equivalent evidence access for the runtime
Auditor is not established. These case findings are not a same-evidence model
capability contest.
This is not a claim that independent auditing is universally unnecessary.

[Raw results](analysis/results.csv) · [Task statistics](analysis/summary_by_task.json) ·
[Group statistics](analysis/summary_by_organization.json) · [Evidence index](evidence-index.json) ·
[Publication/omission index](publication-index.json)
