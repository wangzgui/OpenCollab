# Chapter 3 final project report — EDMA

Updated 4 December 2026. This is documentation integration, not a new study.
The detailed [Chinese final report](FINAL-PROJECT-REPORT.zh-CN.md) and
[delivery navigation](DELIVERY.md) map the four mandatory requirements and the
Auditor-ablation advanced challenge to their existing evidence.

## 1. Delivery status and boundaries

The application, five-task Single/Multi evaluation, framework investigation,
C1 production candidate and focused verification are available. Following
approval, [Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285) was
published with the official fields and approved body. Its archived publication
readback recorded an exact body match and zero comments; feedback was pending.
This documentation task did not refresh that upstream status. No maintainer
endorsement or PR merge is claimed.

All four mandatory course deliverables have evidence, and the separate role
ablation is now indexed as the advanced challenge. Historical full-regression
failures/timeouts remain; focused C1 success is not upstream merge readiness.

## 2. System design and information lifecycle

EDMA accepts tabular data, task description, target, metric and resource limits,
with optional external prediction inputs, IDs/templates and group/time fields.
It produces data profiles, hypotheses and Experiment Cards, code/configuration,
predictions/models, verified metrics, audits, failure/recovery history and reports.
Planner proposes experiments, Executor implements or selects a controlled
pipeline, and Auditor reviews independent evidence. The Python Controller and
Validator enforce scheduling, splits, budgets and measured acceptance; restricted
Docker execution is the OS boundary. Role separation is a hypothesis to evaluate,
not a guarantee of quality.

Controller-mediated handoffs rebuild structured inputs instead of transferring
whole conversations. Cards pass through validation into fresh role sessions.
Repository stores artifacts; Registry associates exact IDs with paths, byte
counts and hashes; Memory Snapshot deterministically extracts trusted task,
experiment, failure, best-candidate and resource state. Persistent history is
not automatically loaded into every role. Session independence separates message
history and execution state, not necessarily OS resources or underlying clients.

Auditor's **Exact-ID Evidence Retrieval** uses `read_evidence(artifact_id)` with
scope/type/size and identity checks, recording successful reads. It is neither
arbitrary path access nor semantic search. Valid IDs and actual reads do not
prove that a cited artifact supports a natural-language claim.

EDMA's field projections, Top-N filtering, structured memory and exact-ID reads
are deterministic application mechanisms. OpenCollab Context Shaping operates
on a session's model-request view: tool-result limits, history trimming and,
when needed, AutoCompact/model summaries. Persisted original history differs
from that view; shaping events are not one-for-one summary requests. The traced
Multi sample had no summary call, while the supplementary Single sample had one.
This is not an implemented cross-role generative summarization protocol.

Structured memory and on-demand exact-ID reads exist. Semantic retrieval,
chunked/paginated evidence access, unified full-text/summary handoff policies,
automatic scientific-summary fact verification and complete crash recovery do
not. Proposed A/B/C information strategies were assessed for feasibility only;
no such comparison was performed.

See the [lifecycle investigation](verification/information-lifecycle-20261204/report.zh-CN.md),
[information-flow source](verification/information-lifecycle-20261204/information-flow.mmd),
[source evidence index](verification/information-lifecycle-20261204/source-index.json)
and [trace facts](verification/information-lifecycle-20261204/trace-facts.json).
Its historical sample and source baseline are explicit; later role envelopes
are not retroactively attributed to that sample.

## 3. Original Single/Multi evaluation

The original EDMA-5 study used five tasks, three independent runs per group/task,
GLM-4.6V and common data, tools, Validator, image, splits and seed. Its shared
budget was 200K/run with 32K/stage. Thirty planned real runs produced 27
deliveries, 73 accepted experiments and 27 eligible training reproductions.
Single/Multi deliveries were 14/15 and 13/15, accepted opportunities 37/45 and
36/45, accounted Tokens 1,669,469 and 996,342. Effective task-level mean Holdout
scores favored Single; Multi used fewer resources. The complete organization
comparison does not isolate roles, context management or permissions.

Post-hoc infrastructure replacements remain a separate analysis. All 36
operational records, original failures, costs and original 30-run statistics
are retained. Adjusted results cannot replace original reliability. Different
metrics are not pooled across tasks; missing predictions remain missing.

[Original report](verification/edma5-evaluation.md) ·
[Original 30 rows](verification/edma5/final-results/results.csv) ·
[Frozen protocol](docs/edma5-experimental-protocol.md) ·
[Replacement/sensitivity report](verification/edma5-infrastructure-replacement.zh-CN.md)

### Supplementary experiment: independent Auditor role ablation

**Motivation and design.** The main comparison mixed role division, Session
structure, context management and permissions, leaving the Auditor's increment
unidentified. A separate Full/No-Audit study therefore ran all five original
tasks three times per group: **30 new runs**, with fresh contexts and frozen
GLM-4.6V, data/splits, environment, tools and common Validator. Each run had a
100K ceiling: 60K for research roles and 40K for auditing, with no transfers in
either direction. No-Audit removed only the independent LLM Auditor, retained
deterministic validation and added no replacement self-review. Historical
200K shared-budget runs were not reused or pooled with this different protocol.

| Measure | Full | No-Audit |
|---|---:|---:|
| Formal runs | 15 | 15 |
| Deliveries | 12/15 | 13/15 |
| Native accepted experiments / opportunities | 26/45 | 41/45 |
| Common Validator-passed opportunities | 33/45 | 41/45 |
| Accounted Tokens, including unknown reservations | 844,523 | 339,058 |
| Model requests | 189 | 86 |
| Eligible independent training reproductions | 12/12 | 13/13 |

No-Audit used **59.85% fewer accounted Tokens**; all five delivery failures remain
and were not replayed. Native acceptance differs by treatment: Full includes
LLM audit, No-Audit deterministic acceptance. It is not common scientific ground
truth. The supplementary common-Validator opportunity denominator (an experiment
with at least one passed attempt, out of 45/group) was clarified during analysis,
not presented as a preregistered primary endpoint.

**Findings and failures.** No substantive scientific defect was observed being
raised by Auditor, confirmed against evidence, then successfully repaired.
Direct Auditor cost was **470,099 Tokens and 98 requests**. Of 41 recorded audit
dispositions, 26 were valid PASS and 15 programmatic fallbacks for missing valid
assessments, not true scientific detections or automatically false alarms.
Nine re-executions had identical source, card and Runner input hashes; see
[retraining forensics](verification/auditor-ablation-20261204/analysis/retraining-forensics.json).

The retained S1–S4 examples show: `missing(age)` wrongly affirmed as age≥71
(S1); worse MAE 142.3816 called an improvement over parent 139.6012 (S2);
validation called Holdout without evidence of actual leakage (S3); and a
No-Audit missingness feature that was constant, an uninformative proposal rather
than automatically invalid science (S4). S1/S2 were not selected final programs.
[Evidence and boundaries](verification/auditor-ablation-20261204/analysis/case-forensics.json)
and [executable checks](benchmarks/auditor_ablation_case_checks.py) are retained.
These cases are not a complete defect inventory or a common group error-rate
denominator; investigator code checks also had more evidence than compact
semantic-review packets.

**Interpretation and limitations.** In this implementation/model/task set with
strong trusted validation, independent auditing imposed clear resource and
recovery costs without demonstrated, confirmed scientific correction benefits.
This does not establish that Auditor is universally ineffective:

- Five tasks and three repeats are a small exploratory sample. Predictive scores
  had no uniform winner: effective means favored No-Audit on T1–T3, Full on T4–T5.
- T5 had only two Full and one No-Audit valid predictions; missing scores are
  not zero, and failure cost is retained.
- All 25 selected final models were Linear; the common Validator enforced key
  scientific constraints, which cannot be credited to Auditor.
- Blinded post-hoc semantic review obtained only **9/30** valid submissions
  (Full six, No-Audit three); budget admission/truncation prevented the others.
  This cannot establish reliable scientific detection, false-positive or escape
  rates; same-model agreement is not ground truth.
- The treatment includes audit feedback, calls, time and scheduling effects,
  not isolated Auditor reasoning ability. Participants were not fully blinded.

New accounting was **1,267,738 Tokens**, including 42,944 unknown reservations:
Smoke 42,421, formal 1,183,581 and post-hoc review 41,736. The historical ledger
anchor plus this scope totals 4,295,743; reservations are not measured usage and
list-price estimates are not cash invoices. This documentation update adds zero
model usage.

[Chinese ablation report](verification/auditor-ablation-20261204/report.zh-CN.md) ·
[English report](verification/auditor-ablation-20261204/report.md) ·
[New 30 rows](verification/auditor-ablation-20261204/analysis/results.csv) ·
[Protocol](docs/auditor-ablation-protocol.md) ·
[Frozen manifest](verification/auditor-ablation-20261204/manifests/protocol-frozen.json) ·
[Evidence/code index](verification/auditor-ablation-20261204/README.md) ·
[Commands](verification/auditor-ablation-20261204/commands.md) ·
[Test results and scope](verification/auditor-ablation-20261204/test-report.md)

## 4. Real framework problem and Issue

C1 concerns bounded-cleanup cancellation abandoning a reliable continuation of
native model transport closure. It is not normal cancellation itself, a security
vulnerability, or a demonstrated cause of EDMA's Provider connection failures.
The [final technical review](verification/final-closure-20261204/c1-final-review.md),
[reproduction](verification/c1-review-20261203/README.md), source/trace evidence,
duplicate checks and [Issue publication record](verification/final-closure-20261204/issue-publication.md)
support [Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285).
Publication is not maintainer acceptance.

## 5. Production improvement and verification

The independent [production commit c2be6131](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9)
on [fix/c1-owned-model-close](https://github.com/wangzgui/OpenCollab/tree/fix/c1-owned-model-close)
retains an owned close Task, isolates cancellable waiters, releases shared
references once and preserves errors/cancellation semantics. See the
[production diff](verification/final-closure-20261204/production.patch),
[63 observations and 122 focused/related tests](verification/final-closure-20261204/README.md),
[four-node follow-up](verification/final-closure-20261204/four-node-followup/report.zh-CN.md)
and recorded overhead/limitations. Never-ending close still requires an event
loop and an upper-layer policy; no universal force-close guarantee is claimed.
Historical full-suite failures/timeouts remain unresolved. No PR was created,
merged or endorsed, and the candidate has not met complete upstream merge checks.

## 6. Review route

Use [DELIVERY.md](DELIVERY.md) for the four mandatory items and the advanced
ablation, then the README, original study, lifecycle evidence, C1 reproduction
and patch, and separate ablation. Public extracts omit raw competition data,
private labels/models and credentials; they are not complete executable private
repositories. Original evidence and history remain intact.

This update changes documentation/navigation only: no production code, frozen
configuration, evidence or ledger changes; no experiment/API/full-suite rerun,
credential access, A/B/C information-strategy experiment, new Issue or PR.
Course delivery readiness does not mean upstream patch acceptance.
