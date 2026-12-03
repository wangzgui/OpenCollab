# Deep source audit evidence

Read [report.zh-CN.md](report.zh-CN.md), [English summary](report.md) and [candidate-register.json](candidate-register.json).

The pre-existing checkpoint, tests and upstream snapshots are preserved. The new investigation continues under continuation-20261203. Its audited PR281 is **fb19c2d3af8bf202366bec20787c6a6a073b9900**. The older upstream/pr281-diff directory belongs to a506850e…; continuation-20261203/pr281-diff is the refreshed complete 286-file aggregate diff.

After the local audit concluded, the user explicitly authorized publication of the reports and supporting reproduction/evidence package to the existing fork branch. Audit-time statements about no commit or push describe the completed investigation, before this delivery authorization. The issue draft remains unsubmitted upstream.

Publication preparation only normalizes two Python import blocks and document whitespace. The executed pre-publication Python sources are retained under continuation-20261203/recorded-test-sources; archived scientific results and raw diagnostics remain unchanged.

## Offline commands

Use an existing compatible OpenCollab development environment. No dataset, model credential, Docker daemon or paid service is required for the new probes. Run the launcher from this directory, substituting absolute paths:

```bash
python run_offline_tests.py --source /path/to/exact-checkout --result /tmp/audit.xml /path/to/deep-source-audit/tests /path/to/deep-source-audit/continuation-20261203
```

The launcher verifies the actual imported source path, removes inherited model API environment variables in that process, and rejects non-loopback socket connections. New tests use deterministic responses or forbid model requests altogether.

The unmodified source is expected to fail the desired-behavior assertions. Tests are not marked xfail to conceal defects. Each probe's finally block releases its own synthetic resources. The combined final collection contains 17 tests; repeated subsets have distinct raw records.

To select a problem, pass its file or -k:
- C1: tests/test_native_close.py, the close tests in test_candidate_regressions.py, and continuation-20261203/test_additional_boundaries.py.
- C2: continuation-20261203/test_pool_admission.py; controls in test_workspace_controls.py.
- C3: tests/test_temporary_ownership.py.
- C4: the parameterized Trace test in test_candidate_regressions.py.

## Experimental repairs

experimental_close_owner.py is an opt-in pytest plugin, **not** a production core patch. Put its containing directory on PYTHONPATH and append -p experimental_close_owner to the launcher arguments. V1 and its failed existing regression remain archived as experimental_close_owner-v1.py.txt and the original XML. V2 preserves underlying cancellation identity.

The pool prototype changes only an independent source export. Its exact one-file diff is continuation-20261203/raw-results/pool-admission-prototype.patch; apply it to a scratch tree at the audited SHA, then rerun test_pool_admission.py and test_workspace_controls.py. Do not alter the frozen EDMA source to reproduce the audit.

## Raw records and capacity

continuation-20261203/raw-results/index.json maps every original raw file to its published bytes or parts, with original length and digest. Two oversized raw XML/log files are split solely to preserve evidence within the repository file-size limit. Reassemble one into a new destination:

```bash
python continuation-20261203/reassemble_evidence.py --name pr281-fb19-expanded-sweep.xml --output /tmp/expanded.xml
```

The summary JSON records every red assertion, environment failure and skip. No failed runs have been replaced by prototype passes. Source imports, before/after commands, repetitions, prior checkpoint outputs and latest PR metadata are retained.

## Limits

No real Git-worktree, Docker-engine, VM, macOS/Windows runtime or destructive process-crash assurance is claimed. Missing Linux Git and the absent project Docker socket are recorded. No upstream Issue, comment or PR is authorized or submitted as part of this delivery.
