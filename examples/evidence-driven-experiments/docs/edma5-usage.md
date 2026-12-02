# EDMA-5 preparation and execution commands

The study is complete: all 30 cells finished, with 27 deliveries and 27/27
eligible deterministic metric reproductions. No remaining model calls are
scheduled. See `verification/edma5/final-results/` and the bilingual final report.
Prior CLI examples document the approved study; they are not a new authorization
to rerun a failed cell or launch additional API experiments.

The exact cached worker image was saved privately as `edma-worker-0.2.tar`, with
archive hash/size in `verification/edma5/worker-image-archive.json`. It is not
committed to Git. On an archive-restoration machine, load that file with
`docker image load --input /private/edma-worker-0.2.tar` and verify the recorded
image ID before using the reproduction command below. Public extracts need
the original user-provided datasets/private archives for full training replay.

Use the existing pinned Linux/WSL environment and recorded worker image. Run these
commands from the application directory. No new dependencies or worker image
changes were needed. Set OPENCOLLAB_API_KEY only in the host process; never put a
real credential in these files or shell arguments. The native transport removes
it from the process environment before candidate execution.

## Offline preparation

```bash
python -m edma.evaluation prepare --archives /private/downloads --output /private/edma5/data
python -m edma.evaluation references --data /private/edma5/data --output /private/edma5/references
```

Archives must retain the five filenames in benchmarks/edma5/tasks.json. Existing
output directories are refused. Keep each complete directory private: it includes
raw/processed data, sample indices, split labels and models. References use the
same trusted Runner and Validator, with no LLM and no fabricated Agent audit.

## Explicitly authorized compatibility

Copy tasks/funding-edma5.example.json outside the checkout and complete it from
current account confirmation. Its placeholders intentionally fail validation.
Do not copy credentials into it. The initial ledger authorizes 50K compatibility
only; the documented 150K revision was separately approved and retains all calls.
A changed ledger authorization must be recorded explicitly, never reset.

The user subsequently approved 200K compatibility plus 6M formal on December 2,
2026. The approved manifest is `verification/edma5/benchmark-manifest-authorized.json`;
the preparation manifest remains unchanged. The authorization-only source update
preserves every scientific task, split, provider setting and scheduled cell.

```bash
python -m edma.evaluation probe --ledger /private/edma5/study.json --funding /private/funding.json --output /private/edma5/probe
python -m edma.evaluation smoke /private/synthetic/single.json --mode single --ledger /private/edma5/study.json --funding /private/funding.json --output /private/edma5/smoke-single
python -m edma.evaluation smoke /private/synthetic/multi.json --mode multi --ledger /private/edma5/study.json --funding /private/funding.json --output /private/edma5/smoke-multi
```

Smoke tasks use existing synthetic data, one candidate and at most 50K per run,
still bounded by the independent compatibility phase cap. They are not formal
study observations. Context policy can additionally be probed with synthetic
tool sequences. All first failures remain archived.

## Freeze, then wait for approval

```bash
python -m edma.evaluation freeze --data /private/edma5/data --references /private/edma5/references/references.json --revision COMMITTED_APPLICATION_REVISION --compatibility /private/edma5/probe /private/edma5/smoke-single /private/edma5/smoke-multi --output /private/edma5/benchmark-manifest.json
```

The revision argument names the actual committed application. The source digest
is computed independently. Reproduce line endings as committed; Python sources
are LF. Freeze records 30 cells/15 pairs, processed inputs, split hashes, worker,
model settings, versions and fixed order. It does not approve paid requests.

After the user approves this exact manifest and total resource cap, update the
private funding record with that total and formal_approved=true. Retain the old
ledger, including compatibility usage. Do not use these commands as permission
to change a budget the user has not approved.

```bash
python -m edma.evaluation authorize --manifest /private/edma5/benchmark-manifest.json --ledger /private/edma5/study.json --funding /private/funding.json
python -m edma.evaluation run-next-pair --manifest /private/edma5/benchmark-manifest.json --runs /private/edma5/formal-runs --ledger /private/edma5/study.json --funding /private/funding.json
```

Each run-next-pair invocation executes exactly the next predeclared pair. Use a
supervised shell loop for the remaining pairs only under the approved study cap;
stop on a nonzero exit or an infrastructure/unknown-usage condition. A previous
active pair blocks continuation pending review. Completed cells are not rerun.
Ordinary unsuccessful Agent runs remain formal observations. No stage performs
Kaggle submission or opens an issue/PR.

## Reproduction and analysis

```bash
python -m edma.evaluation reproduce --manifest /private/edma5/benchmark-manifest.json --runs /private/edma5/formal-runs
python -m edma.evaluation analyze --manifest /private/edma5/benchmark-manifest.json --runs /private/edma5/formal-runs --references /private/edma5/references/references.json --output /private/edma5/analysis
```

Reproduction performs deterministic training only, without an API call. Analysis
keeps every scheduled cell; unrun cells and missing metrics remain missing.
Outputs include raw rows, task/organization summaries, failures, resources,
within-task Pareto analysis and task case evidence for human interpretation.
Original-template external adapters for T3 and T5 run outside the Workflow.
The T3 research artifact retains both class probabilities and restores the
original positive-class-only submission afterwards; T5 restores datetime IDs.

Public extracts intentionally omit private data/models. The exporter records
byte hashes and splits oversized records losslessly. Check credentials, staged
bytes, size limits and raw-data exclusions before publishing. Consult
edma5-experimental-protocol.md for definitions and limitations.
