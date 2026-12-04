# Auditor role ablation protocol — 4 December 2026

This is a new study, separate from the completed Chapter 3 delivery and EDMA-5.
It changes whether the independent LLM Auditor participates, retaining Planner,
Executor, Controller, restricted Runner, deterministic Validator and external memory.
No-Audit uses the existing explicit deterministic-ablation policy; it does not add
self-review or a substitute LLM. Controller acceptance is identified as
controller_ablation, not attributed to a scientific reviewer.

## Historical comparability

The 15 adjusted historical Multi cells (13 originals plus two actual infrastructure
replacements) were checked as candidate controls. They are not the formal Full
cohort here: old runs used 200K/run with shared dynamic budget, whereas the newly
authorized study uses 100K/run and non-transferable role pools. Old evidence,
failures and ledgers remain unchanged; the historical cohort is background only.

## Common frozen conditions

- Framework runtime: original 0d041faca476124d27f9e1d8ce9090decbfc166b,
  imported from the verified isolated checkout. The later C1 core patch is not
  used for this scientific run.
- Scientific application code: frozen source identity and contribution revision
  are in protocol-frozen.json. All five original task inputs, image and splits
  were hash-checked. No data, target, feature-availability rule or Validator change.
- GLM-4.6V / BigModel official Chat Completions, temperature 0, thinking disabled,
  max output 4096, native client and existing safe transport, no fallback.
- Planner and Executor prompt source unchanged. Their public task's audit_policy
  indicates the treatment; this is not perfect participant blinding.
- 3 experiment opportunities, stage cap 32K, unchanged steps, repairs, CPU, memory,
  execution deadline and 900-second task deadline.
- 100K total/run: 60K shared Planner/Executor pool and 40K Auditor pool in BOTH
  groups. No-Audit cannot spend its unused 40K elsewhere. Actual usage is billed
  and reported separately from reserved capacity. New native role calls are
  admitted with the smaller of the ordinary grant and that role pool's remainder.
- New independent Workflow, sessions, directory and memory for every cell.
- 5 tasks × 3 repeats × 2 groups = 30 new cells. Repeat 1 Full then No-Audit;
  repeat 2 reversed; repeat 3 seeded ordering (42). Actual order is frozen.
- No rerun for poor quality, model failure, invalid experiment or early stop.
  Missing metrics remain missing. Unknown provider usage retains full reservation
  and pauses until explicitly resolved/approved; it is never measured zero.

## Authorization and resource safety

The user explicitly authorized replacing 200K/run with 100K/run for both groups.
Incremental authorization is 3,150,000 Tokens: 50K Smoke, 3M formal, 100K post-hoc
review. Historical research usage stays 3,028,005, including 33,880 unknown.
The original 6.2M upper bound remains: the new maximum cumulative usage is
6,178,005. An independent ledger records the new scope and anchors to the original
ledger hash; it does not reset or rewrite history.

Authenticated resource-page observation this turn: GLM-4.6V dedicated balance
5,004,932 Tokens, expiry 2026-12-04 17:14:40 Asia/Shanghai; generic and cash zero.
No claim of a platform-enforced cash lock. Only the checked dedicated entitlement
is used, with provider expiry admission and no model/package fallback. Network,
proxy, security settings and credentials are unchanged. The existing image store
was restarted without a bridge, iptables or forwarding changes; candidate
containers retain all original restrictions.

Smoke failures are separate operational records, never formal cells. One
connection failure retained 8,806 unknown Tokens under explicit current user
approval. A smaller Smoke role grant could not finish structured audit; this was
retained as a budget failure. Full then passed with formal native role grants and
the same strict physical Smoke cap; No-Audit had already delivered. Total Smoke
accounting: 42,421 (including that unknown reserve). No formal protocol was tuned
to improve predictive outcomes.

## Independent post-hoc review

All scheduled runs end before review. A fixed random permutation creates C001–C030
packets with group metadata and original audit verdicts withheld. The private
correspondence map is not passed to reviewers. Hypothesis wording can still reveal
clues; do not claim perfect blinding.

Uniform deterministic checks cover artifact hashes, selected source policy,
partition identity/disjointness, prediction alignment, recomputed Holdout metrics,
external delivery and independent training reproduction of eligible selected
programs. No candidate model is deserialized by the host. Reproduction reruns
frozen code under the restricted Runner.

A separate fresh-session semantic review may use the reserved 100K, at most
3,333 Tokens per packet. It sees the same compact constraints, history and
deterministic-review evidence with explicit text truncation markers. It is a
review of summaries, not a second full-code verifier. LLM flags are provisional
until checked against original evidence, not the sole source of ground truth.
No review finding is sent back to the completed workflows.

Review expense is excluded from run-stage cost and reported separately.
No exhaustive defect universe exists: do not compute a true Defect Escape Rate,
scientific precision or recall from unadjudicated LLM opinions. Report actual
flags, confirmed evidence errors, false positives only when established, and
unresolved cases separately. A citation-format repair is not automatically a
scientific correction or a successful detection.

## Analysis

Report raw rows, task/group sample mean, sample SD, median/range and valid n,
deliveries, effective/planned opportunities, repairs, stops, reproduction,
resource usage, role grants and observed scientific cases. Ratios state their
denominator; zero effective experiments gives undefined cost per experiment.
Accuracy/AUC and MAE are not averaged across tasks. Five tasks and three repeats
are exploratory; aliases do not pin server weights, fixed splits do not establish
cross-split stability and ended competitions may be in pretraining.

Native acceptance is treatment-dependent: Full requires LLM audit while No-Audit
uses deterministic acceptance. It cannot alone establish scientific quality.
Also report the common Validator opportunity rate (distinct experiments with at
least one passed deterministic attempt divided by three), then separate uniform
post-hoc checks and unresolved semantic findings. A larger native acceptance rate
in No-Audit is not automatically a lower scientific defect rate.
This supplementary common-Validator denominator was clarified during analysis;
it is not presented as a preregistered primary endpoint.

Commands and immutable manifests are archived in
[verification/auditor-ablation-20261204](../verification/auditor-ablation-20261204/).
No new upstream Issue or PR and no C1 production changes are part of this study.

## Infrastructure continuation record

The original supervisor stopped after T5-r1-full on an APIConnectionError with
11,377 unknown Tokens. The failed cell was not replayed. Following the user's
continuation instruction, a separate supervisor calls the unchanged frozen
`execute` function for only the unstarted suffix of the immutable schedule.
It verifies source, original harness, data and framework identities, refuses any
partially attempted directory, and checks complete remaining schedule headroom.
This changes operational continuation, not the treatment, task opportunities or
scientific acceptance rules. Connection/time-out exceptions retain their entire
reservation as unknown usage with an explicit approval record. Unauthenticated
HEAD checks use existing routing; neither proxy nor network settings are changed.
The frozen runner and original per-run provider snapshots remain unmodified.
