# Verification navigation — updated 2026-12-04

The final documentation integrates completed studies without changing their
original records. Start with [DELIVERY.md](../DELIVERY.md) and the final project
reports ([English](../FINAL-PROJECT-REPORT.md) / [Chinese](../FINAL-PROJECT-REPORT.zh-CN.md)).

- Original EDMA-5 Single/Multi: [English report](edma5-evaluation.md),
  [Chinese report](edma5-evaluation.zh-CN.md), [original 30 rows](edma5/final-results/results.csv).
- [Infrastructure replacements and sensitivity analysis](edma5-infrastructure-replacement.zh-CN.md):
  kept separate from original reliability and costs.
- [C1 final verification and Issue evidence](final-closure-20261204/README.md):
  focused evidence does not establish complete upstream merge readiness.
- Information lifecycle: [investigation](information-lifecycle-20261204/report.zh-CN.md),
  [flow source](information-lifecycle-20261204/information-flow.mmd),
  [source index](information-lifecycle-20261204/source-index.json),
  [trace facts](information-lifecycle-20261204/trace-facts.json).
- Independent Auditor ablation: [English](auditor-ablation-20261204/report.md) /
  [Chinese](auditor-ablation-20261204/report.zh-CN.md),
  [new 30 rows](auditor-ablation-20261204/analysis/results.csv),
  [protocol](../docs/auditor-ablation-protocol.md),
  [evidence/code](auditor-ablation-20261204/README.md),
  [commands](auditor-ablation-20261204/commands.md),
  [test scope](auditor-ablation-20261204/test-report.md).

The ablation has a different budget protocol from the historical main comparison;
do not pool their statistics. Its incomplete semantic-review coverage is not a
scientific correctness guarantee. A/B/C information-management strategies remain
unimplemented proposals, not executed comparisons.

## Historical first MVP verification — 2026-12-01

The checkpoint below describes the original MVP environment, fixtures and limits,
not the current branch's full status. Its numerical results and original files
remain intact; later real-provider studies are indexed above.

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
upstream pull request was used for these historical MVP checks. Real-model
planning, five-task repeated baselines and role ablation had not yet been studied
at that checkpoint; the later completed studies and their remaining audit-quality
limitations are linked in the navigation above.
