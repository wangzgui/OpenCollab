# EDMA V0.1: real-model pilot results

2026-12-01. This is an exploratory study: one task and one independent run per
organization. All results below come from real GLM-4.5-Air calls, actual OpenCollab
sessions and Docker jobs. Scripted tests are reported separately.

[中文报告](v01-analysis.zh-CN.md) · [Machine-readable comparison](v01-comparison/comparison.json)
· [All real-run extracts](live-v01/index.json) · [Usage ledger](v01-usage-ledger.json)

## Result

| Measure | Single | Multi |
|---|---:|---:|
| Complete task success | No | Yes |
| Accepted experiments | 0 | 3 |
| Planned experiments | 2 | 3 |
| Best accepted validation accuracy | unavailable | 0.8723506744 |
| Final holdout accuracy | not evaluated | 0.8872832370 |
| Submission validation | no submission | passed, 13,840 rows |
| Model calls | 11 | 16 |
| Input tokens | 103,606 | 59,561 |
| Output tokens | 2,579 | 5,084 |
| Total tokens | 106,185 | 64,645 |
| Reported cached input tokens (included in input) | 49,144 | 19,835 |
| Reported reasoning tokens | unavailable | unavailable |
| Total wall seconds | 71.02 | 166.16 |
| Completed search pipeline fit seconds | 1.88 | 5.30 |
| Final holdout + external fit seconds | unavailable | 6.50 |
| Model list-price estimate, CNY | 0.066115 | 0.064034 |
| Actual package deductions / cash charge | unconfirmed | unconfirmed |

Single was faster because it stopped unsuccessfully. Token savings in this run
do not imply a general cost advantage: cache hits, output tiers, different amount
of completed work and organizational differences affect the comparison.

Multi accepted a dummy reference (0.1948458574 validation accuracy), linear
classifier (0.8485067437) and 100-tree Random Forest (0.8723506744). It selected
the forest using validation only, then evaluated the untouched holdout. Independent
source re-execution in the same image reproduced the selected validation accuracy
exactly. The external submission preserves original IDs and sample ordering,
restores the seven original class labels and passes local format verification.
No Kaggle submission or leaderboard tuning occurred. The selected pipeline was
trained on the fixed training partition, without a final all-labeled-data refit.

## Controls and evidence

[Frozen contract](v01-freeze.json) records the exact application source digest,
dependency versions, image ID, data hashes, split identity and effective provider
settings. The source digest remained unchanged across both runs.
Application implementation commit: `beebd9720e28676559c20cbd1dbacd4c49742c8a`.
The framework core and root lockfile remain pinned to `0d041faca476124d27f9e1d8ce9090decbfc166b`.
Both runs used official `glm-4.5-air`, Chat Completions, temperature 0, disabled
thinking, output cap 4,096, 120K total tokens, three experiments, one repair,
two failed experiments, 900 seconds, 120 seconds per execution, one CPU and 2 GiB.
Both had a 36-call upper bound, the same tools, Validator and allowed model families.
Multi roles received subsets of tools; its independent sessions had 16K stage caps.
Single used one continuous session. These are organizational confounders.

The task has 20,758 labeled rows, 13,840 external rows, 16 features and seven
classes. ID is excluded from features. Seed-42 stratified splitting produced
12,454 / 4,152 / 4,152 training / validation / holdout rows. The final holdout
labels and results were never sent to adaptive agent sessions. Original data
stays outside Git; [data metadata](v01-data.json) records input identities.

## What failed and what was repaired

Five preliminary failures remain in the public extracts and private archives:

| Run | Actual failure | Application response / fix |
|---|---|---|
| smoke-001 | Planner declared fixed parameters as tunable | Typed per-model card schema, whitelist and rejection feedback |
| smoke-002 | Prohibited unused pandas/numpy imports; wasteful audit after failure | Actionable static diagnostics; Controller rejects failed execution before LLM audit |
| smoke-003 | Undeclared LogisticRegression n_jobs override; budget stop produced a fake candidate stub | Exact expected/actual diagnostics; explicit model default contract; propagate budget stops; record missing candidate without invented code |
| smoke-004 | Training passed, but audit citations contained descriptions instead of artifact IDs | Typed evidence references and current-ID schema; preserve exact citation requirements |
| smoke-005 | Training passed, audit continuation could not fit its 8K stage | Offline trace analysis; uniformly raise stage cap to 16K before pilot freeze |

The sixth real smoke completed with 10,474 tokens and four calls. It also passed
independent source reproduction. None of these application changes relaxed the
Validator, executed generated code on the host, or replaced a real audit with a
mock PASS. Controller-origin rejection is explicitly marked; Controller-origin
PASS is forbidden. Schema output uses the native SDK's structured tool path.

The pilot still exposed model noncompliance. Single first supplied `task.json`
as the candidate source, then used attribute access on a dictionary card. Its next
linear candidate passed deterministic checks (0.8588631985 validation accuracy),
but its requested PASS omitted the required validation citation; Controller stored
INSUFFICIENT_EVIDENCE. The subsequent repair could not fit the remaining budget:
20,088 conservative input tokens were needed with only 13,815 remaining. This
candidate is **not accepted**, and that exploratory value is not the table's
best accepted validation result. No final holdout or submission exists for Single.

All three Multi candidates initially imported prohibited numpy and then repaired
successfully. The real Auditor read execution and Runner evidence and issued
three accepted PASS verdicts. It did **not** demonstrate detection of a substantive
scientific flaw in this run: deterministic checks found the code violations.
Do not attribute those rejections to independent Auditor reasoning.

These findings support application protocol/context improvements. They do not
yet establish an upstream OpenCollab defect. No upstream issue or PR was created.

## API, resources and verification

Real probes passed text generation, auto Function Calling, tool-result continuation
and native SDK structured output. A separate post-pilot enabled-thinking text probe
also passed (211 tokens, reasoning content returned); both formal groups stayed
disabled. Provider-enforced strict JSON Schema and enabled-thinking full agent/tool
workflows were not tested. Timeout, 429, authentication errors, missing usage and
unknown charges were exercised with offline HTTP fixtures, not induced live faults.

[Regression XML](v01-tests.xml): **64 passed in 208.56 seconds**, including real
Docker and actual SDK Workflow tests. Whole-repository Ruff passed, all four import
contracts were kept, dependency checks passed, and the framework pin check passed.
The full upstream pytest suite was not rerun in V0.1; earlier observations remain
in [the first-MVP record](README.md).

Explicit authorization evolved 150K → 180K → 240K → 360K without resetting usage.
Final usage: **65,295 smoke/probe + 170,830 pilot = 236,125 tokens**, all calls
settled, no unknown reservations. The combined list-price estimate is **CNY
0.19769704**, based on reported cache usage and documented model tiers. This is
not a cash invoice or confirmed free-package consumption. Those values remain
null. The active package's console-confirmed expiry is 2026-12-04 17:14:40 +08:00;
requests require renewed eligibility after expiry. Credentials are not archived.

Complete repositories (including private data and models) are retained locally
outside Git under the workspace's `runs/v01/`. Public `live-v01/` directories are
explicit publication extracts with file hashes and exclusion manifests. Byte
parts concatenate in numeric order to reconstruct large trace/prediction files.
Generated Python snapshots use `.py.txt` in public extracts; their publication
manifest maps original artifact names to those paths without changing any bytes.
The original complete repositories are required for `edma reproduce`; an extract
does not pretend to be an executable repository. Private archives must not be pushed.

## Next iteration

1. State the exact dictionary input contract with one concise valid code example;
   detect source-path submissions and invalid card attribute use earlier.
2. Reserve completion/audit headroom before another experiment, and compact Single
   history around immutable evidence references. Apply the same available tools
   and total-resource policy before a new frozen comparison.
3. Separate evidence-format repair from code repair so a missing citation does not
   require regenerating an already verified pipeline. Test both modes equally.
4. Introduce controlled scientific-error cases to assess Auditor value, then expand
   to at least five tasks and three independent repeats for key comparisons.

One public competition and one run per group cannot establish statistical
significance, robustness, broad generalization or an isolated agent-count effect.
Public competition contamination in pretraining cannot be excluded. The model
alias does not identify an immutable serving revision. Native token reservation
is conservative, not the provider tokenizer. Actual swap-limit enforcement was
unavailable on this host; no swap-isolation claim is made.
