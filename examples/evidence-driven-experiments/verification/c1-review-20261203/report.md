# C1 cancellation/cleanup technical review

Date: 2026-12-03. [Full Chinese report](report.zh-CN.md), [reproduction](README.md), [new Issue draft](issue-draft.md).

## Decision and narrower claim

A focused reliability Issue remains worthwhile. Lead with the framework's bounded close_session_resources path, rather than claiming every cancelled async close is a language or framework bug. The helper correctly returns False; the observed gap is the lack of a public continuation after it interrupts the owned close.

Remove the broad “permanently impossible to close” wording. The probe manually releases its synthetic resource afterward. No historical EDMA outage, production frequency or security impact is attributed to C1.

Keep Session and its native-client chain in one Issue. Direct-client retry supports the diagnosis; it need not force maintainers to introduce an independent physical-close Task at every layer.

## Upstream status

Main remains 0d041faca476124d27f9e1d8ce9090decbfc166b. PR281 advanced during review from fb19c2d3 to d156b5d01c8866c525cb170d56b454ce6e18b032. The four-file change does not modify the C1 close implementations, and all focused verification was actually rerun on the new head.

PR257 establishes shared-reference and transport-originated-error identity behavior; do not regress it. PR280's actual diff concerns request-admission cancellation contexts, not this close continuation. No exact visible issue was found in the saved searches. Connector discussion calls failed, so public REST conversation/inline/review endpoints were checked separately; nine successful snapshots returned zero items. This does not exclude private or deleted discussion.

See [duplicate table](upstream-review.md) and the retained actual code diffs, metadata and access records.

## Evidence

A standalone script builds the real Session → LLMClient → OpenAI → httpx chain. MockTransport forbids requests and holds a synthetic file. Event-controlled caller cancellation and the framework cleanup deadline leave that resource open after retry. Direct-client retry returns early. Ordinary close controls succeed.

A supplementary real AsyncHTTPTransport/loopback Socket probe also reproduces with an explicit Event gate at AnyIOStream.aclose. Ungated normal close succeeds. The gate is instrumentation: no uninstrumented production/default-transport incidence claim is made.

Three source trees were tested independently. Each has three repetitions of the five minimal modes, three gated loopback repetitions, one ungated control and four pytest invocations: 69 subprocess units total.

| Verification | main | PR281 fb19 | PR281 d156 |
|---|---:|---:|---:|
| Root-cause/control matrix | 3 failed / 7 passed | 3 failed / 7 passed | 3 failed / 7 passed |
| Selected existing lifecycle/late-usage/RunControl tests | 68 passed | 72 passed | 72 passed |
| Same existing tests with archived V2 | 68 passed | 72 passed | 72 passed |
| Native desired-behavior and origin-identity tests with V2 | 6 passed | 6 passed | 6 passed |

The matrix includes clearly marked diagnostic interventions and one V2 hanging-owner control; it is not purely an unchanged-framework success suite. Existing tests passing is not a full SDK/combined persistence/workspace-lifecycle proof. Raw red results remain intact.

## Technical conclusions

The Session latch also means logical reference release, so setting it before await is not intrinsically wrong. Resetting it risks duplicate reference release, and resetting both framework latches still cannot undo native httpx's closed state. A lock does not shield an interrupted await.

External waiter cancellation, helper-deadline cancellation and transport-originated CancelledError must remain distinct. The existing framework requires preserving the original transport-error object; Python does not promise the same identity across arbitrary waiters. The archived V2 preserves that contract while shielding the retained close owner.

Both public API boundaries need a coherent policy, but implementation can share one physical-close owner. Shield alone is not lifecycle management: retain strong ownership, consume results, expose pending state and remove settled owners. A truly nonterminating provider cannot be guaranteed both bounded waiting and completed cleanup. Record incomplete state and apply explicit backpressure/recovery policy.

[Design review](design-review.md) covers all eight questions and production regression risks. No core production change was made. Full SDK, other platforms/Python versions, indefinite close supervision and combined late-accounting/persistence/workspace release remain future work.

The new package is authorized for the existing fork branch. No upstream Issue or PR has been submitted.
