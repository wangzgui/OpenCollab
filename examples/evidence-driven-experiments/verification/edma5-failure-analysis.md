# EDMA-5 preparation failures

The numbered list below records preparation/compatibility failures, before
formal evaluation, not part of the eventual 30-run success denominator.
After approval, one Single completed and an application infrastructure defect
paused the first pair; see [the incident record](edma5/formal-interruption.md).

After the approved recovery, the first three complete pairs and T4 Single
delivered. Two subsequent provider connection/timeout failures are recorded
[separately](edma5/provider-connection-pause.md), without retries or proxy blame.

1. Initial offline reference harness passed fold=0 to final T2 holdout. The
   Validator rejected declared training scope and row alignment. Fix: use the
   base prepared view for final evaluation. Both initial diagnostics and final
   passing references remain saved. The Validator was not weakened.
2. Initial GLM-4.6V funding adaptation still limited user-confirmed package
   records to old Air budget profiles. It rejected before any network request.
   Fix: model-specific, fresh independent EDMA-5 confirmation. A regression
   verifies there is no Air entitlement fallback.
3. New run wrapper initially supplied max_calls to create_transport rather than
   setting the returned transport's field. It raised before any network call;
   the wrapper was corrected. Actual subsequent SDK/Docker smoke runs passed.
4. Small initial Smoke allocations lacked complete request/output reservations.
   Single stopped before final audit; Multi's audit output was truncated at 368
   tokens and its recovery could not be admitted. Reported consumption remains
   21,997 and 15,829. The user approved 150K cumulative compatibility, and both
   50K scopes passed without changing scientific prompts or acceptance rules.
5. Two synthetic context probes used repeated identical empty tool arguments;
   loop protection stopped the stateful reader. Correcting the probe to explicit
   indices and using the existing public continuation mechanism completed eight
   rounds. This is not presented as a discovered framework bug or benchmark win.
6. A new metrics unit fixture supplied str instead of Path to file_hash. Its
   failed XML is retained; the fixture was fixed and later tests passed.

The formal failure taxonomy, denominators and handling are preregistered in the
protocol. A failed model run is retained; infrastructure uncertainty or unknown
usage pauses the study. No rerun-to-win selection or upstream issue was created.
