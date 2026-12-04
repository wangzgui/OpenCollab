# Evidence-Driven Multi-Agent Experiment System

Chapter 3 Delivery: [DELIVERY.md](DELIVERY.md)

Research evidence: [DELIVERY.md](DELIVERY.md) links the system, original EDMA-5 evaluation,
C1 issue and candidate patch, and Auditor ablation to their existing `verification/` records.
The course link sheet and integrated PDF report are delivered separately from this repository.

Independent Auditor ablation study: [protocol, evidence and results](verification/auditor-ablation-20261204/README.md).
This new Full/No-Audit study is separate from the historical Single/Multi EDMA-5 evaluation.

Information lifecycle: [investigation](verification/information-lifecycle-20261204/report.zh-CN.md),
[flow source](verification/information-lifecycle-20261204/information-flow.mmd),
[source index](verification/information-lifecycle-20261204/source-index.json) and
[trace facts](verification/information-lifecycle-20261204/trace-facts.json).

A controlled, evidence-preserving tabular experiment application built on **real
OpenCollab Workflow and Session primitives**. The application lives in this fork's
`examples/evidence-driven-experiments/`. Historical EDMA studies used unchanged
framework commit `0d041faca476124d27f9e1d8ce9090decbfc166b` (OpenCollab 0.9.6).
This project branch now also contains the separately validated C1 lifecycle patch;
that later patch was not used for the frozen scientific experiments.

## Chapter 3 final delivery

See the [final report](FINAL-PROJECT-REPORT.md), [detailed Chinese report](FINAL-PROJECT-REPORT.zh-CN.md),
[final C1 recheck](verification/final-closure-20261204/README.md) and
[Issue final draft](verification/final-closure-20261204/issue-final.md).
Original evaluation and [post-hoc infrastructure replacements](verification/edma5-infrastructure-replacement.zh-CN.md)
remain separate. The original 30 runs and all 36 operational records are preserved.
[C1 Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285) has been submitted
after approval and a fresh duplicate check. Maintainer feedback is pending;
there were zero comments at publication readback. No PR has been created.
The production candidate passes focused checks; earlier full-suite failures and
timeouts remain unresolved, so this is not a claim of merge readiness.
The final reports and DELIVERY.md now also integrate the information-lifecycle
investigation and the separate Auditor-ablation advanced challenge, including its
failed runs and limited semantic-review coverage. No A/B/C information-strategy
experiment is claimed.

[中文说明](README.zh-CN.md) · [Design and contracts](docs/design.md) ·
[Validation record](verification/README.md) · [V0.1 real-provider pilot protocol](docs/pilot-v01.md)

## V0.2 development

EDMA-5 is complete: 30 real GLM-4.6V runs, 27 deliveries, 73 accepted experiments
and 27/27 eligible deterministic training reproductions. All three connection
failures remain recorded; no cell was rerun. See the [final evaluation](verification/edma5-evaluation.md),
[frozen protocol](docs/edma5-experimental-protocol.md) and
[study commands](docs/edma5-usage.md). Single had better task-level mean Holdout
scores; Multi used fewer tokens. The small study does not establish general superiority.

V0.2 adds declarative execution, bounded evidence repair, native context controls,
CPU boosting, training-fitted feature recipes, group/time/CV evaluation and final refit.
[Architecture and commands](docs/v02-architecture.md), [change log](CHANGELOG.md)
and [framework investigation](docs/v02-framework-investigation.md) describe the changes.
The historical V0.1 results below retain their original scope.
See [V0.2 execution and research record](verification/v02-analysis.md) for real-run
cohorts, retained failures, regression evidence and resource-accounting limitations.

## Current delivery boundary

The full multi-experiment control loop is implemented, including data profiling,
planning contracts, generated pipeline submission, real Docker execution,
deterministic verification, evidence-linked auditing, one repair per experiment,
history-dependent planning, selection and final evaluation. Single and multi modes
share the Controller, Runner, Validator, repository and total resource limits.

**V0.1 has passed real BigModel text/tool/structured-output probes and a complete
real-model Docker smoke, including independent evidence-based auditing.**
See [the current V0.1 record](verification/v01-status.md) for pilot results and limits.
The real S4E2 pilot completed: Multi accepted three experiments and reached
88.7283% final holdout accuracy with a locally validated submission; Single failed
before acceptance. [Results and limitations](verification/v01-analysis.md) preserve
both outcomes. This is one task and one run per group, not a general superiority claim.
The first MVP's offline acceptance uses a
clearly labeled scripted transport in `tests/`, while running actual OpenCollab
sessions and actual sandboxed scikit-learn jobs. It verifies software behavior,
not LLM planning quality, auditor reasoning quality or multi-agent superiority.
Test doubles are never used as a production execution fallback.

`edma api-probe`, `edma run`, `edma freeze-pilot` and `edma compare-pilot` are
documented in the [pilot protocol](docs/pilot-v01.md). Only the authorized official
GLM-4.5-Air endpoint is allowed. A newly rotated environment credential and verified
funding confirmation are required before live requests; none are bundled here.

## Supported scope

- CSV tabular input, target column, task description and optional unlabeled test CSV.
- Classification: accuracy, balanced accuracy, weighted F1; binary ROC AUC.
- Regression: RMSE, MAE, R².
- Random/stratified holdout, group, chronological, K-Fold and Stratified K-Fold protocols.
- Numeric/categorical features, missing-value handling and generated sklearn
  mean/median imputation, optional standard scaling, degree-1/2 numeric feature
  expansion and explicit feature subsets inside a Pipeline. Categorical encoding
  follows a fixed missing-value/one-hot protocol.
- Candidate families: dummy reference, linear, random forest and extra trees;
  plus HistGradientBoosting, LightGBM, CatBoost and XGBoost CPU in image 0.2.
  Bounded tree/iteration parameters, without exhaustive hyperparameter search.
- Small local tasks: up to 200 features, input file <=100 MiB; profiling is
  bounded to 100,000 development rows. Group/time protocols require an explicit split column.

Inputs whose target/split requirements cannot be satisfied are rejected explicitly.
Identical feature rows spanning evaluation partitions are reported for semantic
review. Repeated measurements may require a future group-aware protocol; duplicate
features alone do not prove leakage.

## Installation (Linux or WSL2 Linux)

From a clone of [the application fork](https://github.com/wangzgui/OpenCollab):

```bash
git switch feat/evidence-driven-experiments
uv sync --locked --extra dev --python 3.11
. .venv/bin/activate
uv pip install -e 'examples/evidence-driven-experiments[test]'
cd examples/evidence-driven-experiments
python scripts/check_framework.py
```

For the exact recorded controller/test dependencies, run `uv pip sync
requirements-test.lock` from this directory with that virtual environment active.
Use an isolated environment; do not install them into the system Python.
Native Windows Python is not a supported OpenCollab execution host. Keep runtime
environments and large Docker data on the Linux filesystem when using WSL2.

## Build the trusted worker image

With a running Linux Docker engine:

```bash
docker build -t edma-worker:0.1 docker
python -m edma.cli doctor
```

Image building downloads trusted dependencies and can use network access.
**Candidate containers always use `--network=none`.** The image does not contain
the Controller, labels for evaluation, credentials or an LLM client configuration.

The optional `scripts/start-test-docker.sh` starts an isolated test engine from
official Docker binaries using caller-specified paths. It exposes a private Unix
socket, no TCP endpoint and no bridge. For this optional engine, trusted image
building needs `docker build --network=host ...`. Do not use host networking for
candidates. Stop the test engine after use; it is not a production service.

## Input and offline commands

```bash
python -m edma.cli make-fixtures /tmp/edma-fixtures
python -m edma.cli profile /tmp/edma-fixtures/synthetic.json --output /tmp/edma-profile
```

Fixtures include synthetic data and the Iris/Diabetes datasets bundled with
scikit-learn; the command does not download a dataset. Their upstream attribution
is available in `sklearn.datasets.load_iris().DESCR` and `load_diabetes().DESCR`.
Generated CSVs and private run data should stay out of Git history.

Minimal task JSON, with data paths relative to the JSON file:

```json
{
  "csv": "train.csv",
  "test_csv": "test.csv",
  "target": "label",
  "description": "Compare compact pipelines with a reproducible validation protocol",
  "kind": "classification",
  "metric": "accuracy",
  "mode": "multi",
  "seed": 42,
  "limits": {
    "max_experiments": 3,
    "repair_attempts": 1,
    "max_failures": 2,
    "total_tokens": 60000,
    "stage_tokens": 8000,
    "max_steps": 12,
    "max_cost": 1.0,
    "wall_seconds": 900,
    "execution_seconds": 60,
    "cpus": 1.0,
    "memory": "1g",
    "pids": 64
  }
}
```

`test_csv` is optional and must contain exactly the feature columns without target.
If `id_column` is set, both CSVs must also contain a complete unique ID column;
it is excluded from features and preserved separately. Optional `sample_submission`
defines output columns and original-ID ordering. `submission_type` is `label` or
`probability`; `probability_columns` maps class labels to named probability columns.
Use `kind=regression, metric=rmse` for a regression task. A final holdout is kept
separate from adaptive validation even when an external unlabeled test is supplied.
External predictions also produce `final-external.submission.csv`, with row identity
and the original target label names restored for classification.

Run the **test-only** end-to-end acceptance harness, without any model API:

```bash
python tests/run_offline_acceptance.py /tmp/edma-fixtures/synthetic.json \
  --mode multi --output /tmp/edma-acceptance-multi
python tests/run_offline_acceptance.py /tmp/edma-fixtures/synthetic.json \
  --mode single --output /tmp/edma-acceptance-single
python -m edma.cli inspect /tmp/edma-acceptance-multi
python -m edma.cli reproduce /tmp/edma-acceptance-multi --output /tmp/edma-reproduced
python tests/run_offline_acceptance.py /tmp/edma-fixtures/synthetic.json \
  --mode multi --inject-first-error --output /tmp/edma-recovery-test
```

Output directories must not already exist. This prevents overwriting prior evidence.
The application API is `edma.workflow.run_with_opencollab(task, root, llm=..., pricing=...)`.
It requires an explicitly supplied transport and pricing; `llm=None` is rejected.
The production CLI supplies the native BigModel transport after authorization.
There is no implicit provider fallback or API environment file. Marking a task
successful additionally requires valid external predictions and submission when requested.

## Tests

```bash
pytest tests -q
EDMA_DOCKER_TESTS=1 pytest tests -q
ruff check src tests scripts
```

The first command explicitly skips Docker tests. The second requires real Docker
and fails if its image, daemon or isolation is unavailable. Keep the two outcomes
separate. The real-framework integration tests require the pinned Linux installation.

## Repository and reports

Each run contains:

- `summary.json`, `report.md`: application outcome, comparisons, failure analysis,
  selection, final evaluation, versions, limits and cost-estimate caveats.
- `events.jsonl`: iteration decisions, plan rejections, attempts, audits and stop reason.
- `registry.json`, `artifacts/`: immutable published cards, source, parameters,
  predictions, serialized models, validation, audit and selection references.
- `private-data/`: split protocol, feature partitions and encoded labels; never
  exposed to agents or mounted wholesale into candidate containers.
- `executions/`: exact inputs, trusted worker, raw stdout/stderr and Runner records.
- `opencollab/`: native workflow manifest, per-session history and trace.

The host never deserializes candidate joblib/pickle models. They are evidence
artifacts; reproduction re-runs the frozen source in the same worker image.
Keep the complete private run directory and cached recorded image for reproduction;
the public evidence extracts in `verification/raw/` intentionally omit private inputs/models.
SHA-256 identifies the exact code/data crossing the execution and publication
boundaries. It detects post-verification changes, not scientific truth.

## Limitations and delivery status

V0.1 real-model pilot findings are linked above. Historical scripted token
counters in acceptance runs are fixture counters, not measured provider billing.
Cost authorization conservatively uses the larger configured token rate; usage
not reported by a transport cannot be recovered. Limits prevent further requests,
but cannot guarantee an exact provider invoice ceiling for in-flight requests.

Code-policy checks constrain pipeline builders; they are not a Python sandbox or
a proof against every leakage path. The OS boundary is Docker, verified separately.
Containers share the host kernel and are not a defense against kernel exploits.
Auditors can still be wrong, especially when roles use the same model.
Single mode is a self-review baseline and makes no claim of independent auditing.

Selection uses adaptive validation; final holdout results are never sent back for
another planning round. A failed final evaluation remains a failed final evaluation.
Runs are immutable and inspectable; automatic crash-resume is not implemented.
The five-task repeated Single/Multi comparison is complete. C1 was submitted as
[upstream Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285) and is
awaiting maintainer feedback. The production candidate passed 122 focused and
related tests and the recorded native-close comparisons; see [delivery evidence](DELIVERY.md)
for the 63 observations and the separate four-node follow-up. Historical full-suite
failures and timeouts remain: this is not full green CI or PR merge readiness.
No PR was created and no upstream endorsement is claimed. The historical main
comparison does not isolate individual mechanisms. A separate
[Auditor ablation](verification/auditor-ablation-20261204/README.md) now records
30 new Full/No-Audit runs; it estimates the complete audit-policy effect and
retains failures and incomplete semantic-review coverage.
