# V0.1 integration status — updated 2026-12-02

Execution date: 2026-12-01. [Results and failure analysis](v01-analysis.md)
· [中文报告](v01-analysis.zh-CN.md) · [Raw comparison](v01-comparison/comparison.json).

## Live-study status

| Phase | Status | Evidence boundary |
|---|---|---|
| Production API integration | Implemented | Native SDK client and real GLM responses, plus regression tests |
| Account/model permissions and package eligibility | Verified for current study | Authenticated console shows applicable active resource package; official resource-first deduction rule verified |
| Real-model compatibility probes | Passed | Actual text, Function Calling, tool continuation, SDK structured output; separate enabled-thinking text probe |
| Real-model smoke | Passed on sixth run; five failed runs preserved | Real generated source, Docker training, deterministic validation, independent evidence reads and PASS; independent source reproduction matches |
| Competition data acquisition/inspection | Completed from user-supplied S4E2 zip | 20,758 train / 13,840 test / 16 features / 7 classes; private data outside Git |
| Generic task/ID/submission integration | Implemented | Synthetic regression tests and real Docker tests |
| Frozen Single/Multi pilot | Completed | Single failed; Multi accepted three experiments and passed holdout/external/submission checks |
| Real-model result comparison | Completed, exploratory only | Single 106,185 tokens / no accepted experiment; Multi 64,645 tokens / 88.7283% holdout; selected validation reproduced exactly |

The live probe initially consumed 699 real tokens; all failed smoke calls remain
charged. Smoke/probes consumed 65,084 tokens through the sixth run (10,474 for
the successful run). Initial 150K authorization was explicitly expanded to 180K,
240K, then 360K: current smoke 120K, pilot 240K, 120K per pilot group.
The multi-stage cap was raised from 8K to 16K before freeze because actual audit
evidence-read continuation required more conservative input headroom. No acceptance
rule was relaxed. No assistant Kaggle download was needed:
the user supplied the correct competition archive. Its metadata and input hashes
are in `v01-data.json`; no raw competition CSV is committed.
Only locally entered credentials are read; no credential value is present here.
Cash spending was not shown as disabled. Resource coverage was verified separately;
actual package deductions and cash invoice amounts remain unconfirmed until reconciliation.
After the separate 211-token thinking probe, final cumulative usage is
65,295 preliminary + 170,830 pilot = 236,125 / 360,000 tokens, across 60 settled
calls. Combined model list-price estimate: CNY 0.19769704; not a cash invoice.
Full regression: 64 passed in 208.56 seconds. Raw results, traces, failed cases
and publication manifests are in `live-v01/`; complete private archives remain
outside Git in the workspace's `runs/v01/`.

## Files and responsibilities

All paths below are relative to the application directory.

| Files | Change |
|---|---|
| `src/edma/provider.py` | Native BigModel client, explicit model/protocol/settings, credential/error boundary, reported usage and CNY pricing |
| `src/edma/study_budget.py` | Durable explicit authorization revisions, pre-request reservations, unknown-charge blocking |
| `src/edma/live.py` | Production entry point, funding prerequisite, code/image/data/dependency freeze, one run per pilot group |
| `src/edma/compatibility.py` | Text, function call, tool continuation and real SDK schema probe entry points |
| `src/edma/submission.py` | ID preservation, sample ordering, label/probability output and submission validation |
| `src/edma/study_report.py` | Controlled comparison checks, usage/stage aggregation and explicitly limited interpretation |
| `src/edma/cli.py` | `run`, `api-probe`, `freeze-pilot`, `compare-pilot` commands |
| `src/edma/contracts.py`, `src/edma/data.py` | Generic task fields, ID exclusion, private identity/template snapshots |
| `src/edma/application.py`, `src/edma/reporting.py` | Partial final-result preservation and complete-task success semantics |
| `src/edma/workflow.py` | Effective model configuration, role telemetry and credential-safe provider records |
| `src/edma/execution/worker.py` | Pipeline fit wall-time instrumentation and actionable estimator-default diagnostics; execution contract unchanged |
| `tasks/obesity-risk.example.json`, `tasks/funding.example.json` | Task example and deliberately unconfirmed funding template; no credentials/data |
| `tests/test_provider.py` | Native SDK + HTTP fixture tests, credential boundary, timeout/errors, usage, actual Workflow and production entry-point behavior |
| `tests/test_submission.py`, `tests/test_study_report.py` | IDs/probabilities/ordering, full-task failures, aggregation and mismatched-control rejection |
| `tests/test_docker_integration.py` | Existing real-container Multi integration additionally verifies original IDs and reversed template order |
| `.gitignore`, READMEs, `docs/pilot-v01.md` | Local data/credential exclusions, current behavior and reproducible pilot protocol |

## Scope and remaining verification

HTTP fixtures validate software behavior without contacting a model. They do not
verify BigModel model access, actual tool reliability, resource-package deductions,
cash billing or model planning/auditing quality. Docker and native Workflow tests
exercise real execution machinery; they do not change this live-model boundary.

Both formal groups used disabled thinking. A separate post-pilot enabled-thinking
text request passed and returned reasoning content; this does not verify the
complete enabled-thinking tool workflow. Provider-enforced strict
`response_format=json_schema` is unverified. Application schemas use the native SDK's structured
tool-submission path, whose real-provider probe passed. The `auto` tool-choice
adapter follows BigModel's documented restriction and was exercised by real requests.

Account cost fields remain null. Official list-price tiers were checked from the
[primary pricing documentation](https://docs.bigmodel.cn/cn/guide/start/pricing.md);
the current conservative authorization rate is CNY 8 per million total tokens.
No actual free-package or cash-consumption number can be inferred from this rate.

The framework core, root package configuration and official lockfile are unchanged
from the fixed OpenCollab commit. The full upstream pytest suite was not rerun in
this round; the first MVP's unresolved full-suite observation remains documented
in `verification/README.md`. No upstream issue or pull request was created.

Before live work, use [the execution protocol](../docs/pilot-v01.md), verify the
account prerequisites and retain the durable study ledger. Do not reset it to
obtain a successful run or to add budget.
