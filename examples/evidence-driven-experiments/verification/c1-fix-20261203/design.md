# C1 production change: ownership and regression risks

This change is scoped to model close continuation. EDMA scientific configuration,
original runs and Token ledgers are not changed. The production baseline is
upstream `0d041faca476124d27f9e1d8ce9090decbfc166b`, also the core in the fork's
starting commit `5ccac7ccf75708093d95447ded1cee9bce8f90b1`.

## Ownership model

`ResourceClose` is an application-layer primitive using only the standard
library. It owns one asynchronous close operation; `wait()` creates it once and
shields it from each caller's cancellation. It retains a strong Task reference
on the facade and in a process-local pending set until settlement. The latter
prevents asyncio's weak Task references from abandoning an operation after its
public facade is dropped. The completed Task remains on the facade for repeated
waits; it leaves the pending set through a done callback.

The owner captures a resource-originated `BaseException` as its terminal result.
Waiters rethrow that same object. This specifically preserves the existing
provider-originated `CancelledError` identity regression contract without
confusing it with an externally cancelled waiter's exception. Capturing the
outcome also prevents an unobserved Task-exception warning if all waiters leave.
It does not turn a failed close into successful resource cleanup.

Session keeps one model-close owner for native clients and explicitly opted-in
custom LLM ports. Native `LLMClient` independently keeps one transport-close owner because
it is also a directly usable public client. In the native Session path these
are two Tasks with different responsibilities, not two transport calls. The
existing Session reference-count release and close-error recording remain in
the model operation. Attached runtime closer ordering stays outside it, as in
the original public `aclose()` sequence.

Custom ports that do not declare `supports_close_continuation = True` retain the
original cancellation contract. The first production candidate shielded every
custom close, but the unchanged `test_session_lifecycle.py` exposed a real
compatibility regression: a custom port can intentionally finish closing only
when cancelled. Suppressing that signal changes a successful SDK cleanup into
an error. The corrected candidate preserves this behavior, and leaves the nine
original tests unchanged. Opt-in is a literal boolean, not a truthy arbitrary
attribute. C1 continuation is therefore automatic for native clients and
available explicitly to custom providers; it is not imposed on legacy providers.

## State and cancellation

```text
not started --first waiter--> retained owner running --settle--> success / resource error
                                   |
                          waiter cancelled
                                   |
                          owner keeps running
                                   |
                         later waiter joins it
```

- During the model-close stage, a caller cancellation propagates promptly to that caller. It is not cached as
  the transport's failure, and does not release a shared reference twice.
- A framework cleanup deadline can cancel its waiting `Session.aclose()` Task;
  the helper still returns incomplete cleanup. The retained close is observable
  and a later public call waits for the same operation.
- If the resource itself raises `CancelledError`, the owner stores that actual
  failure. It is not restarted automatically. Both it and ordinary close errors
  retain identity on repeated public calls.
- Multiple waiters share the same Task. One cancelled waiter does not cancel the
  others. Closed Session ownership is not reacquired by a retry.

The old `_llm_closed` and `_closed` fields continue to be start/release latches;
they are not evidence that an operating-system resource has closed. Completion
comes from the owned operation. No flag rollback is used: httpx may already have
marked its own client closed before its awaited transport close finishes.

Attached-runtime shutdown keeps its pre-existing cancellation policy. These
tests do not promise prompt cancellation in every preceding Session shutdown
phase or change the SDK's existing incomplete-cleanup error policy.

## Runtime integration

Session exposes `pending_close_tasks` and includes that work in existing pending
cleanup observation. The close owner excludes itself when asking RunControl to
finish, avoiding a self-dependency after physical close has completed. Reading
the property outside a running event loop remains supported.

Two higher-level abort paths need to distinguish irreversible closure from
execution they can terminate:

- Standalone Agent `_terminate_session_tasks` does not cancel pending model close.
  It still returns non-quiescent while that work remains.
- Workflow environment abort similarly retains pending Session close owners.
  Existing execution cancellation and environment-abort policy remain active.
- Workflow's cleanup join shields its child owners so cancellation of the join
  itself cannot cancel model closure through `gather` propagation.

These changes are necessary integration of C1, rather than a separate change to
the SDK's deadline or success policy. The SDK still reports an incomplete cleanup
as an error. No delayed close is retroactively relabelled a successful original run.

The synthetic opted-in SDK provider advertises the capability in its test class;
ordinary legacy-provider tests continue to exercise their original cancellation
completion/error behavior. This is an explicit policy distinction, not a relaxed
resource-release assertion. The native transport and real Socket regressions
continue to use actual native clients.

## Scope boundaries and costs

An owner that never finishes remains retained. A deadline cannot simultaneously
guarantee both a prompt return and physical release of an arbitrary hanging
resource. This patch makes incompleteness observable and preserves continuation;
it does not invent a transport-independent force-close API. Applications should
stop admitting new work after repeated incomplete cleanup and use an external
process boundary if they require a hard resource ceiling. Adding a global quota
or silently discarding pending owners would be a separate policy change.

Keep the event loop alive to settle retained work. Process termination, loop
shutdown, or explicitly cancelling the owner Task itself is outside the protected
waiter-cancellation contract. No Task cancellation is swallowed indefinitely during
interpreter shutdown. Async objects are not made safe for cross-loop concurrent use.

Normal native Session close creates two Tasks; direct native client close creates
one. Retaining terminal outcomes also retains their traceback graph until the
facade is collected. The pending registry must remove settled Tasks. A dedicated
microbenchmark records Task counts, close-phase wall time and Python allocation
peak for 200 native clients, three times per version; it does not measure real
network latency or whole-process RSS.

## Required regressions and review concerns

The production tests cover normal close, explicit/repeated caller cancellation,
multiple waiters, bounded helper deadlines, a deliberately blocked transport,
shared snapshots, resource error identity, provider-originated cancellation,
owner retention and retirement, and real loopback Socket release. SDK tests
exercise normal public Agent execution followed by cleanup timeout, the later
termination retry, Workflow abort and cancellation of its cleanup join. Existing
snapshot, late usage, observer and summary-client tests remain unchanged.

Remaining review risks include alternate event loops, Python 3.10–3.14 and macOS/
Windows behavior, provider-specific shutdown behavior, global admission policy
for indefinitely hanging resources, and the interaction with PR #281's evolving
autosave/workspace finalization. A normal close or a selected test pass is not
evidence of every one of those combinations. Full-suite failures and skips must
remain visible; they are not waived by the C1-specific results.

## Contribution boundary

The production-only branch should contain just core code, its two test files and
paired Session-lifetime documentation. EDMA evidence belongs to the existing
research branch. Do not propose a PR containing the entire EDMA development
history. The English Issue and PR descriptions are drafts for user review; no
upstream Issue, comment or PR is created by this work.
