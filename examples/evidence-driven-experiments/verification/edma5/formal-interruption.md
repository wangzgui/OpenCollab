# EDMA-5 first-pair infrastructure interruption

## Recovery approval

The user explicitly approved continuing without rerunning the completed Single.
The [approval record](recovery-review.json) binds the corrected manifest and the
unchanged original Single summary. Recovery began on December 2, 2026, after
verifying the same source, worker image, data and scientific configuration. The
observations and pending decision below describe the earlier pause; they are
retained as history. The remaining member alone is launched, with no new budget
or scientific-protocol changes.

## Observed state on December 2, 2026 (Asia/Shanghai)

The user approved 6.2M cumulative tokens: 200K compatibility and 6M formal.
The initial approved execution manifest is `benchmark-manifest-authorized.json`,
source commit `45c454f0ddc41ff74bd553190bd6aa1fefe71b99`. All earlier manifests
remain intact. This is an application infrastructure incident, not evidence of
an OpenCollab defect or a comparison between organizations.

T1-r1-single completed three accepted experiments and final delivery. It used
90,871 tokens over 17 calls. Its selected candidate e002 passed independent
Docker training reproduction with exactly matching validation MAE. T1-r1-multi
has no run directory and made no request. No other formal cell started.
The ledger contains 71 settled calls (54 compatibility plus 17 formal), no
unknown usage, and 208,734 cumulative tokens. The first pair remains active
with its Single member marked completed. It has not been cleared or restarted.

## Root cause and reproduction

`provider.create_transport()` intentionally consumes the host environment key
using `os.environ.pop`. This keeps it unavailable to Agent/candidate execution.
The new `evaluation.study.run_next_pair()` created two transports sequentially
without retaining the host credential between members. The second construction
therefore fails before any API call. The independent missing-credential
reproduction records a safe ProviderFailure and zero additional calls in
`pair-interruption-reproduction.json`.

The private Windows supervisor also used terminating PowerShell error handling
around native stderr. A WSL localhost warning became NativeCommandError and
obscured the child's actual exit result. Its first log is empty; this absence is
retained, not described as a complete error log. The observed supervisor error
was NativeCommandError at run-edma5-formal.ps1 line 10.

## Implemented correction

The trusted pair controller now removes the incoming environment key before
starting the pair and keeps it only in a local host-memory variable. Immediately
before each transport construction it supplies an ephemeral environment copy;
the unchanged transport consumes it before Agent/candidate execution. A finally
block removes any leftover copy on exceptions. There is no global credential
cache, disk persistence, Agent input, candidate environment or network change.
Missing incoming credentials are rejected before creating an active pair.

The Windows wrapper and supervisor now allow native stderr and inspect the
actual child exit status. They still halt on nonzero exit. Historical wrappers
are preserved privately. No scientific prompt, tool permission, estimator,
split, task budget, Validator, worker, or acceptance rule changed.

The focused offline suite passes 30 tests, including both pair members receiving
the credential, cleanup after either member fails, no automatic completion of an
interrupted pair, and authorization boundaries. Offline doubles test orchestration
only; they are not formal results or replacement model responses.

The full application regression with real Docker enabled passes **104 tests in
319.28 seconds**; see `edma5-post-interruption-full.xml`. Native-stderr probes
preserve both successful exit 0 and failing exit 7 (`native-stderr-test.json`).
Their first attempt used an absent /usr/bin/python3; the original diagnostic is
retained privately and the check reran using the existing pinned interpreter.
The [published Single evidence](../live-edma5-formal/T1-r1-single/PUBLICATION.json)
and [reproduction-aware results](first-pause-verified-results/results.jsonl)
retain this one observed cell and 29 explicit `not_run` cells. The earlier
first-pause analysis is preserved separately before reproduction completed.

## Pending recovery decision

The user's formal-run protocol requires pausing for infrastructure defects and
confirmation before refreezing/continuation. No further real requests are made
pending that decision. The proposed plan retains the completed Single exactly,
records its original source/manifest identity, and starts only the unstarted
Multi under the corrected infrastructure revision. The other 28 cells keep the
predeclared order and scientific configuration. The report must expose the two
infrastructure revisions rather than relabel the first result. No run is selected,
discarded or rerun based on predictive quality. All consumption stays charged.

The proposed corrected manifest is evidence for review, not permission to modify
the active ledger binding or start the remaining member. Those actions require
the specific recovery approval.
