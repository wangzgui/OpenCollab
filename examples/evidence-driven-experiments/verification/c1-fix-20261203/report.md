# C1 production fix and validation

The native close-continuation defect reproduces on main `0d041faca476124d27f9e1d8ce9090decbfc166b` and PR281
`10a44072a06e3ed476929c2c9b82e4bf4669e31e`. The focused production code is `c2be613124529c093b9693e1b63e53c387c8a3a9`.
See the [Chinese technical report](report.zh-CN.md), [Issue draft](issue-final.md),
[PR draft](pr-draft.md), [design](design.md), [results](results.json), and [raw index](raw-results/index.json).

The final focused run passed 122 checks with no failures or skips.
Full repository attempts are **not all green**; exact disjoint-shard outcomes and original-source controls
are preserved in results.json. Timeouts mean incomplete execution, never a pass. Matching original failures
are baseline evidence rather than proof of an identical cause. Standard hosted CI remains required.

The change retains a native model-close Task independently of cancelled waiters, preserves shared-reference
release and resource-originated exception identity, and exposes pending closure to SDK cleanup. Legacy
custom ports keep their cancellation contract; continuation is an explicit opt-in. Current execution Tasks
remain observable. Initial candidate regressions and test-harness startup failures were retained and corrected.
The test launcher initially omitted Python from subprocess PATH. Correcting this authoring-environment
mistake cleared 103 of 117 previously failing nodes; the remaining 14 had 10 failures and 4 passes on
the original-source control. Final four-group results are separate from the preserved earlier attempts.
Unmatched authored-workflow startup timeouts remain unresolved; no claim of completely green CI is made.

Seven native scenarios were repeated three times per compared source, with ordinary-close controls and a real
local TCP probe. The latter injects an explicit close gate; it is not production-frequency evidence. There is
no security claim or attribution of historical EDMA Provider outages to C1. Benchmarks record extra Tasks,
close-phase allocations and latency; they do not measure whole-process RSS or live-network performance.

No paid inference was used. The research ledger and 5,096 original EDMA run files were unchanged.
Pending close needs a live loop and a cooperative resource; indefinitely blocked close, shutdown, custom
dependency graphs, alternate task factories, other platforms/Python versions and a production port to PR281
need further coverage. Issue and PR publication remain subject to user review.

Final broad verification is incomplete: available JUnit records show 3,215 passes, 5 failures and 46 skips; three groups reached their 1,200-second bound, and agents/runtime has no final JUnit. There are 14 observed failing nodes across failure logs: 10 also failed original-source controls, two passed them, and two were not included in that control. These distinctions are explicit in results.json. Full green regression remains an unfinished acceptance condition.
