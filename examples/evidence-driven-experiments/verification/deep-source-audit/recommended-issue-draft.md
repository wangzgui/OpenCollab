# Draft only — no upstream issue submitted

Suggested title: Preserve an owned native-client close when its Session or cleanup waiter is cancelled

## Summary

On OpenCollab 0.9.6/main 0d041faca476124d27f9e1d8ce9090decbfc166b, cancelling a pending Session.aclose can permanently abandon its owned model transport close. The same failure remains on Draft PR281 head fb19c2d3af8bf202366bec20787c6a6a073b9900. Its new close lock addresses concurrent waiters but not cancellation of the underlying close.

This is an offline lifecycle reproduction. No model API, benchmark data, Docker or cloud resource is required.

## Reproduction

Run deep-source-audit/run_offline_tests.py with --source pointing to either exact tree and --result pointing to a new XML file. Select tests/test_native_close.py, or the cancellation tests in tests/test_candidate_regressions.py. test_additional_boundaries.py additionally exercises direct LLMClient.close.

The probe builds a real Session and native LLMClient/OpenAI/httpx chain. A custom MockTransport holds a synthetic file while an asyncio.Event pauses aclose. Its request method is forbidden. Cancel the close waiter after entry, or let close_session_resources reach its deadline; then permit closure and await Session.aclose again.

## Actual behavior

Session._llm_closed and LLMClient._closed have already been set. Session latches the interrupted CancelledError, so later closes rethrow it. Direct client closure also returns without completing the underlying close. The synthetic transport resource remains open until the test's own finally cleanup.

This demonstrates the failure with a cancellable custom native transport. It is not evidence that every default httpcore shutdown leaks, nor an estimate of production incidence.

## Expected behavior

External cancellation must remain observable to the caller, while the framework retains a close owner until settlement or exposes an explicit recoverable cleanup state. Starting close must not be indistinguishable from completing it.

## Root cause

- application/session.py:271 on main, :303 on the inspected PR281: close latch before await and sticky BaseException.
- adapters/llm/client.py:268: native client close latch before awaited SDK closure.
- application/session_lifecycle.py: close_session_resources cancels pending closes at the bounded cleanup deadline.

The bounded helper therefore supplies a normal framework trigger, in addition to explicit caller cancellation. Existing reference-count and per-Session lock fixes do not preserve this pending operation.

## Evidence and proposed direction

Five cancellation cases consistently fail on both source versions in three independent repetitions. A sixth concurrent-close control is already fixed by PR281 and is not proposed as a new issue.

A local opt-in retained-close-owner prototype passes six boundary tests. A naive version broke the existing transport-originated CancelledError identity contract; that failure was preserved. A revised prototype also passes the existing snapshot/model-lifetime suites (39 main, 41 PR281). These are directional experiments, not a production-ready patch.

Consider one retained shielded close owner at the Session and native-client boundaries; distinguish close requested, pending, completed and failed; preserve shared-owner accounting, cancellation origin/identity, late usage, observer lifetime and bounded outer shutdown. A never-finishing close must stay explicitly pending rather than hanging the public caller indefinitely.

## Environment and limitations

Python 3.11.14 on WSL Linux, openai 2.36.0, httpx 0.28.1. Detailed source references, commands, XML and raw logs are in the accompanying report and evidence index. Full production SDK, other OS/Python versions and long-running cleanup behavior still require validation. No historical EDMA outage is attributed to this reproduction.
