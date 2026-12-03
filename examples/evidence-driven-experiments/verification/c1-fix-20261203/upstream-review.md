# Upstream C1 review — 2026-12-03

Main remains `0d041faca476124d27f9e1d8ce9090decbfc166b`. The inspected
PR #281 head is `10a44072a06e3ed476929c2c9b82e4bf4669e31e` (open draft).
Raw REST responses, exact source extracts and query results are retained under
`upstream/`. An error is never interpreted as an empty search result.

| Item | State at inspection | Relation to C1 |
| --- | --- | --- |
| [PR #257](https://github.com/RISE-X-Lab/OpenCollab/pull/257) | Merged | Shared Session model lifetime and provider close-error identity. These contracts are retained and tested; cancellation-safe close continuation is absent. |
| [PR #280](https://github.com/RISE-X-Lab/OpenCollab/pull/280) | Merged | Request admission/cancellation and lifecycle corrections, rather than a retained transport-close owner. Current main still reproduces C1. |
| [PR #281](https://github.com/RISE-X-Lab/OpenCollab/pull/281) | Open draft; head above | Session close lock, persistence and cleanup changes overlap the lifecycle area. Actual Session/native close bodies remain interruptible. Current-head probes reproduce C1. Its evolving autosave finalizer requires separate integration review before a port. |
| [PR #278](https://github.com/RISE-X-Lab/OpenCollab/pull/278) / [Issue #276](https://github.com/RISE-X-Lab/OpenCollab/issues/276) | Historical terminal-trace fix | Terminal trace reporting is different from transport close continuation. Preserved from the previous audit. |
| [PR #279](https://github.com/RISE-X-Lab/OpenCollab/pull/279) / [Issue #277](https://github.com/RISE-X-Lab/OpenCollab/issues/277) | Historical Duo isolation fix | Different ownership domain. No C2/isolation change is included. |

Fresh all-state searches used `Session.aclose`, `LLMClient.close`,
`CancelledError`, `"transport close"`, `"cleanup cancellation"`,
`close_session_resources` and `"resource ownership"`, scoped to the upstream repo.
Matching words do not establish a duplicate. Relevant source, current draft
changes and actual same-condition reproductions were checked.

Public conversation, inline-comment and review endpoints for PRs 257, 280 and
281 returned zero entries and no further-page link. This does not mean maintainers
have never discussed C1 elsewhere. No dedicated C1 report was located by the
recorded queries. Search again immediately before public submission.

CONTRIBUTING and the bug form were reread. The Issue draft follows its
problem/reproduction/mode/interface/provider/version/log fields. Public text is
English; the Chinese report explains the evidence and limits.

## Reproduction-based exclusion of an already-fixed issue

Original standalone MockTransport and loopback probes ran against the exact
current PR #281 export, with three independent repetitions and normal controls.
They retain C1's failing outcome. This narrowly shows that the tested behavior is
not fixed at that head; it is not a claim to have reviewed every line of the large
draft or to have invalidated its other lifecycle changes.

## One issue or two?

Use one Issue. Session and native LLMClient are different entry points to the
same close-lifecycle failure. Fixing only one leaves custom ports or direct
native clients uncovered. Keep their responsibilities distinct; do not require
two physical transport calls, two shared-reference releases or a prescribed
implementation from maintainers.
