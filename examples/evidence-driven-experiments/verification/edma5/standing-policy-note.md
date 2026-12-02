# Standing provider-failure accounting policy

After ten observed cells and three connection-related failures, the user
explicitly approved [this standing policy](standing-provider-failure-policy.json).
It replaces repeated individual accounting confirmations for the same narrow
class of failures. It does not retrospectively alter a run or its raw usage.

Only APIConnectionError/APITimeoutError with absent usage and no HTTP status are
eligible. The whole original request reservation remains charged; actual usage
and cash fees stay unknown. Authentication errors, usage overruns, pending
requests and unrelated infrastructure faults still halt for review. Five
offline regression cases verify reservation preservation and those exclusions.

Each eligible run remains failed, is never rerun, and stays in all denominators.
Two consecutive connection-failed runs trigger unauthenticated readiness checks;
after three expected authentication rejections (no key, no inference), the next
unstarted cell may begin. Model requests themselves are never retried. The
frozen model, settings, messages, scientific roles, task data, splits, tools,
worker, acceptance rules and per-run resource limits are unchanged.

The host-only [supervisor source](supervise-edma5-policy.py.txt) reuses
run_with_opencollab through the existing evaluation.execute entry. It admits the
predeclared pairs under 400K capacity, starts only the next unstarted member,
and preserves pre-review ledger snapshots. No Agent reads supervisor state or
other runs' results. Credentials remain only in trusted host memory and their
ephemeral transport environment copy; they are never logged or archived.

This is an operational protocol amendment after observing infrastructure
failures. It must be reported as such, rather than claiming every cell used an
identical manual accounting workflow. It applies equally to both organizations
for all subsequent cells; no prompt tuning, score-driven selection, model retry,
added scientific opportunity or operating-system network change is involved.
