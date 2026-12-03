# OpenCollab deep reliability audit

Date: 2026-12-03. [Full Chinese report](report.zh-CN.md). Local HEAD remains 5e43e7ed7d6a05e0a79897d930232f9b9dc8041e; main is 0d041faca476124d27f9e1d8ce9090decbfc166b. Latest audited PR281 is fb19c2d3af8bf202366bec20787c6a6a073b9900 (397 commits, 286 changed files), checked again before reporting.

Delivery update: after the audit concluded, the user separately authorized publishing these reports and supporting evidence to the existing fork branch. Statements about no commit or push below describe the audit phase. No upstream Issue, comment or PR is included in this delivery.

## Findings

Four reproducible correctness categories remain on main and the audited PR281:

| ID | Finding | Priority and limits |
|---|---|---|
| C1 | Cancelled Session/native-client close permanently abandons the transport close | P1, conditional on interruption during transport closure; first feedback recommendation |
| C2 | Cancellation while a nonisolated pool acquire waits behind release abandons a newly opened native workspace descriptor | P2, specific no-borrowed-environment branch; repeated events can exhaust descriptors |
| C3 | Local temporary-file cleanup deletes never-owned or replaced files | P2 baseline, conditional data-loss consequence; related category already described in closed unmerged PR19 H-40 |
| C4 | A complete valid 1.1 MB Trace record is writer-accepted but cannot be reopened through the fixed 1 MiB recovery tail | P2 evidence/continuation correctness |

Do not equate failing assertions with independent bug count. Seventeen final desired-behavior probes yield main 6 passed / 11 failed, PR281 7 passed / 10 failed. Multiple tests cover each category. A concurrent-close early return on main is covered by PR281 and excluded from the four uncovered categories. The earlier Schema/RunControl candidate remains a feature request, not a correctness defect.

## Verification

Actual Session, LLMClient, OpenAI/httpx close, LocalEnvironment, WorktreePool, Tracer and SQLite lease paths are exercised. Deterministic Events control cancellation/release timing. No paid model responses are generated. Native close uses MockTransport whose request path is forbidden; synthetic resources are reclaimed by the tests after the failing framework behavior is observed.

The 12 close/trace/temporary probes independently repeat three times per source with identical outcome counts: main 2 passed / 10 failed, PR281 3 passed / 9 failed. Five pool-admission/control probes repeat three times per source: 4 passed / 1 failed. The one-file pool prototype passes all five three times.

A close-owner runtime prototype is deliberately separate from unmodified results. V1 fixes six probes but breaks one existing CancelledError identity case; both failure and source are retained. V2 passes six probes plus 39 main / 41 PR281 native snapshot/model lifetime tests. It is not a production patch: full SDK, cleanup-observer, persistence, late-usage and hung-close behavior still need validation.

Expanded existing-test sweeps report:
- main: 335 passed, 15 failed, 15 skipped. Fourteen failures are missing Linux git; one is a one-second scheduling timeout.
- PR281: 390 passed, 22 failed, 40 setup errors, 15 skipped. Failures/errors correspond to missing Linux git.
- The exact scheduler timeout node passes three independent reruns on each source. It is retained as an inconclusive observation, not a new budget defect.

[Machine test summary](continuation-20261203/test-results.json), [candidate register](candidate-register.json), [source index](continuation-20261203/source-index.json).

## Coverage and duplication

Reviewed current contribution/runtime/evaluation documents and the historical architecture survey, keeping its 816f365 scope distinct. All 286 PR281 aggregate per-file patches are extracted. Focused call-chain review is not represented as line-by-line review of every changed file.

PR278 and PR279 already address terminal reactivation traces and Duo candidate Bash isolation. PR284 is open for Qwen startup system projection. PR281 covers substantial writable restore, deadlines, budget and cleanup work, including the tested concurrent-close case. PR257's native model reference ownership does not prevent C1's cancellation loss. PR19 and PR43 are closed unmerged historical work; related descriptions are not mistaken for merged fixes.

Linux Git is absent. The existing Docker CLI cannot reach the project daemon socket. No VM/SSH service is used. Native Git/Docker/VM and cross-platform/process-crash verification remain explicitly unverified; adapter doubles and SQLite are not substitutes for those results.

## Delivery and boundaries

The earlier checkpoint and sources remain intact; continuation files and raw evidence are additive. No frozen EDMA configuration or core checkout source changed. No model API, OS network change, commit, push, remote mutation or public Issue/PR occurred.

C1 is the strongest feedback candidate, with C2 a smaller independent repair. C3 should be additional evidence for a known category; C4 can be a focused Trace correction. Neither synthetic reproduction nor a passing prototype proves historical EDMA impact or production-wide savings.
