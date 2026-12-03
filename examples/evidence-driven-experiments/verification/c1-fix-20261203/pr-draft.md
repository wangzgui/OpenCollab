# fix(runtime): retain owned model closure across cancelled waiters

When bounded Session cleanup cancels a pending native model close, the transport
can remain open while the Session/native-client close latches prevent a useful
retry. Retain one close owner independently of its cancellable waiters. Repeated
and concurrent waits join that operation, shared Session references release once,
and resource-originated exceptions keep their identity.

Native clients advertise close continuation. Custom ports opt in with
`supports_close_continuation = True`; legacy ports keep their original cancellation
contract, including completing a close in response to cancellation. Session and
SDK cleanup expose pending closure and avoid aborting its owner. Workflow cleanup
joins shield the owned tasks. Only the close owner excludes itself during terminal
notification; unrelated current execution remains observable.

## Validation

- New deterministic regressions cover native Session/client cancellation,
  deadlines, concurrent/repeated waits, shared snapshots, provider errors,
  retained ownership and real local TCP Socket closure. No inference is used.
- The final focused run has **122 passed**, including unchanged Session lifetime,
  cancellation-completion, Agent runtime, late usage, observer and summary tests.
- Before/After native probes use identical scenarios and three independent
  repetitions. Original failures and development-candidate regressions remain
  archived rather than removed.
- Exact full-suite, lint, architecture, dependency and application regression
  outcomes are recorded in the accompanying report. This draft must not be
  interpreted as a green hosted CI result; inspect failures, skips and environment
  limits before publication or merge.
- Final proper-environment broad checks have 3,215 passes, 5 failures and 46
  skips in available JUnit records. Three groups hit their predeclared 1,200-second
  limit; agents/runtime did not produce final JUnit after termination. These
  counts are incomplete, not the full suite total. Earlier broad attempts and
  original-source controls remain archived. This PR is not ready for publication
  or merge until full regression and unresolved differences are cleared.

## Costs and limits

Retained closure needs a live event loop and a cooperative transport. A permanently
blocked provider stays pending and observable; this does not provide a generic
force-close operation or a process-exit resource guarantee. Native Session close
adds two owner Tasks and direct native client close adds one. The paired
microbenchmark records close-phase allocations and latency, not whole-process RSS
or real-network performance. Non-default event loops, task factories and custom
close dependency graphs need additional coverage.

Based on upstream main `0d041fac`. PR #281 still reproduces C1 at inspected head
`10a44072`; this branch does not merge or claim a tested port onto that draft.
No EDMA science configuration, historical evaluation result or Token ledger is
changed in the production-only contribution. The Issue is prepared separately
and has not been submitted; add its URL only after approval and publication.
