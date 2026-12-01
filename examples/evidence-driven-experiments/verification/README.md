# First MVP verification — 2026-12-01

## Application checks

The application suite was run in WSL2 Linux with the pinned OpenCollab source and
official `uv.lock` environment, plus the application's recorded numerical/test
dependencies. Docker tests were explicitly enabled, not skipped.

```bash
EDMA_DOCKER_TESTS=1 pytest tests -q
ruff check src tests scripts
```

Final result: **27 passed, 0 failed, 0 skipped** on the final lockfile-built image
(202.30 seconds). The machine-readable result is `application-tests.xml`. The suite covers
profile/split reproducibility, malformed inputs, duplicate proposals, evidence
tampering, budget boundaries, false PASS rejection, repair limits, two session
organizations, native trace/usage accounting, actual classification/regression
execution, preprocessing/parameter agreement, denied host/network access,
read-only inputs, CPU/memory/PID quotas, hostile archive links, timeout cleanup,
external prediction alignment/label restoration and independent reproduction.

## Continuous experiment acceptance

All model responses below are **scripted test fixtures**. Training, prediction,
metric recomputation, native Workflow/Session execution and Docker isolation are
real. The listed tokens are fixture-reported counters, not paid-provider usage.
These runs do not estimate a multi-agent advantage or real LLM task success.

| Test case | Mode | Experiments | Attempts | Final metric | Outcome |
|---|---|---:|---:|---:|---|
| Synthetic classification | Single session | 3 | 3 | Accuracy 0.9375 | Completed |
| Synthetic classification, injected wrong estimator | Independent multi sessions | 3 | 4 | Accuracy 0.9375 | Rejected once, repaired once, completed |
| Bundled public Diabetes regression | Independent multi sessions | 3 | 3 | RMSE 54.03085309500451 | Completed |

Raw summaries, decisions, predictions, source, validation, audit and native traces
are in `raw/`; `raw/index.json` is the machine-readable index. The injected error
is a labeled negative test, **not a discovered framework bug**.

The original full run repositories, including private labels, split snapshots and
serialized models, are kept in the local workspace's `runs/` directory outside
the Git checkout. Publication extracts intentionally omit them and must not be
passed to `edma inspect`/`reproduce` as complete repositories. Recreate a full run
using `tests/run_offline_acceptance.py`, or use the complete local archive.

Deterministic reproduction requires the recorded trusted worker revision and a
locally available recorded image ID. Rebuilding the Dockerfile pins package
versions and the base image, but does not promise the same byte-identical image
ID across builds. The earlier acceptance image and final lockfile-built image
have the same recorded numerical package versions; their image IDs differ.

## Framework checks

Framework implementation, root `pyproject.toml` and `uv.lock` remain unchanged from
`0d041faca476124d27f9e1d8ce9090decbfc166b`.

- Root Ruff check: passed.
- Architecture import contracts: all four kept.
- Dependency hygiene (`deptry`): passed.
- Upstream full pytest attempt: stopped at **550 passed, 1 failed**. The failed
  authored-child snapshot test still reported `running` after its wait interval.
- The exact failed test rerun alone: **1 passed**.

See `upstream-attempt.log`, `upstream-attempt.xml` and `upstream-target.xml`.
The full upstream suite is **not claimed green**. The isolated pass suggests
timing/environment sensitivity, but establishes no root cause. No upstream test
was weakened, skipped to obtain a green claim, or patched; no issue was filed
from this observation. This path is not used by the application's direct
Workflow role orchestration.

An earlier development environment installed newer SDK dependencies and could
not collect all upstream tests because `httpx` was missing. It was replaced with
the repository's official locked environment before the recorded framework attempt.

## Environment and limits

`environment.json` records the controller and Docker versions. Worker versions
and actual resource observations are present in each execution record. The local
Docker engine reports no swap-limit support; CPU, memory and PID limits were
checked from actual container cgroups. This delivery does not claim a swap cap.

No paid model API, remote model endpoint, API credential setup, GitHub issue or
upstream pull request was used for these checks. Real-model planning quality,
auditor quality, five-task repeated baselines and ablations remain future work.
