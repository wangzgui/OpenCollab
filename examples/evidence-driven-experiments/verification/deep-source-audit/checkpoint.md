# Deep source audit checkpoint

Status: in progress. Started 2026-12-03. No paid model API, remote mutation, commit or push is authorized.

Local starting commit: 5e43e7ed7d6a05e0a79897d930232f9b9dc8041e. Preserve the earlier framework-investigation package and Schema/RunControl candidate.

Plan: refresh upstream main and PR281 full diff; inspect known issues/PRs; map FSM/restore; independently test persistence races, budget accounting, cancellation/cleanup, isolation and evidence; retain positive and negative results; rank confirmed nonduplicate defects; write the complete Chinese report.

Historical archive and real-token ledger remain read-only. All probes use temporary directories and offline responses. Investigation source changes belong only in this new directory unless an isolated experimental copy is explicitly identified.

## Checkpoint after first three hypotheses (not final)

- Main is still 0d041faca476124d27f9e1d8ce9090decbfc166b. Latest PR281 inspected is a506850e17c1f8ef31988f8b9f36fc449fbcd0bb (387 commits, 284 changed files). All 284 per-file patches are retained under upstream/pr281-diff. Exact source trees were exported read-only to /root/.cache/opencollab-deep-audit-20261203/{main,pr281}; original checkout source unchanged.
- The requested historical architecture survey was removed from current main. It was retrieved from 77478ca33ebe3f9df6dca877c36a9aeb148d48a9^ and retained with its historical warning. It describes 816f365, not the current tree.
- Main existing FSM/restore/cancellation/budget sweep: 126 passed. PR281 enlarged sweep incl autosave ownership and native local file ownership: 204 passed. XML files are in /root/.cache/opencollab-deep-audit-20261203/results/.
- New red regressions: tests/test_candidate_regressions.py yields 3 failed / 2 passed on BOTH main and PR281. Two distinct problems: (1) valid 1.1 MB trace record accepted by writer cannot be reopened due fixed 1 MiB recovery tail; (2) Session close cancelled midway becomes permanently unretryable, and bounded close_session_resources triggers the same loss. Equal-grant lease identity suspicion refuted: dataclass eq=False already exists.
- tests/test_native_close.py verifies problem (2) through real LLMClient -> OpenAI SDK -> httpx transport close, no model requests. Both caller cancellation and cleanup deadline leave a synthetic owned file descriptor open, then Session.aclose only rethrows sticky CancelledError. PR281: 2 failing regressions. Cleanup is handled by the probe afterward.
- tests/test_temporary_ownership.py on PR281: all 3 desired-behavior tests fail. Failed exclusive temporary creation pre-registers an existing filename and cleanup deletes the never-owned file. Successful temporary creation followed by name replacement makes remove_file/cleanup delete an unowned successor. UUID collision is injected deterministically; do not claim it is common. Actual native filesystem calls, synthetic temp workspaces only.
- PR19 (closed UNMERGED) previously describes related temporary ownership concerns; do not call that a merged fix or claim this category was never discussed. PR281 does not change _env_local.py. Need finish duplicate analysis and severity calibration.
- No paid/model requests, commits, pushes, remote edits or OS network changes. Linux Git, gcc and Docker are not on PATH; Windows Docker default location absent. An existing outer .tools/docker.tgz may provide the previous local Docker CLI; inspect/reuse if useful. No tools installed.

Remaining: continue scheduler/budget/isolation/evidence audit, native Docker availability, further deterministic controls, main/native ownership cases, repeat stability, narrow experimental fixes if justified in independent private copies, complete source/PR coverage and final bilingual report with honest limits. Do not stop at these first findings.
