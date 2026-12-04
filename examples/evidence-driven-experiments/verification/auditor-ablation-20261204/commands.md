# Reproduction and collection commands

The scientific runtime imports OpenCollab `0d041faca476124d27f9e1d8ce9090decbfc166b`
from an isolated checkout. Set `PYTHONPATH` to that checkout followed by this
application's `src`. Use the locked Linux Python 3.11 environment and the recorded
Docker image. Do not replace the runtime with the later C1-patched branch.
All candidate executions use the restricted Docker Runner.

```sh
python -m pytest tests -q --junitxml=application-regression.xml
python -m pytest tests/test_auditor_ablation.py tests/test_ablation_posthoc.py -q
python -m ruff check src/edma/role_budget.py src/edma/ablation_ledger.py \
  src/edma/workflow.py benchmarks/auditor_ablation*.py \
  tests/test_auditor_ablation.py tests/test_ablation_posthoc.py
```

The initial complete application regression was run before subsequent ledger and
post-hoc tests were added. Its exact collection and later supplement reports are
retained separately; overlapping focused tests are not counted twice.

Real-run commands require a local protected credential and private funding
attestation. The attestation is not a public configuration template; never insert
credentials into command arguments or share private data snapshots.

```sh
python benchmarks/auditor_ablation.py prepare --root "$STUDY" \
  --original "$ORIGINAL_MANIFEST" --historical-csv "$ADJUSTED_HISTORICAL_RESULTS"
python benchmarks/auditor_ablation.py smoke --root "$STUDY" \
  --historical-ledger "$HISTORICAL_LEDGER" --funding "$LOCAL_FUNDING" \
  --smoke-task "$SYNTHETIC_TASK" --smoke-suffix=-budget-check --smoke-group=full
python benchmarks/auditor_ablation.py freeze --root "$STUDY" --revision 0a9a3a459695df4a0420b9b9caecef118fded357
python benchmarks/auditor_ablation.py run --root "$STUDY" \
  --historical-ledger "$HISTORICAL_LEDGER" --funding "$LOCAL_FUNDING"
```

The frozen manifest records all actual Smoke identities, input hashes, role
envelopes and run order. Do not rerun `prepare`, `freeze`, Smoke or formal cells
inside an existing study directory. Following an authorized connection-usage
pause, `auditor_ablation_continue.py` resumes only the never-attempted suffix:

```sh
python benchmarks/auditor_ablation_continue.py --root "$STUDY" \
  --historical-ledger "$HISTORICAL_LEDGER" --funding "$LOCAL_FUNDING" \
  --approval "$LOCAL_CONTINUATION_APPROVAL"
```

After all scheduled cells end, deterministic review, independent training
reproduction, then isolated semantic review are run in that order:

```sh
python benchmarks/auditor_ablation_analysis.py --root "$STUDY" --output "$ANALYSIS" --reproduce
python benchmarks/auditor_ablation_review.py --root "$STUDY" --analysis "$ANALYSIS" \
  --historical-ledger "$HISTORICAL_LEDGER" --funding "$LOCAL_FUNDING" \
  --approval "$LOCAL_CONTINUATION_APPROVAL"
python benchmarks/auditor_ablation_summary.py --root "$STUDY" --analysis "$ANALYSIS"
python benchmarks/auditor_ablation_case_checks.py --root "$STUDY" --analysis "$ANALYSIS"
```

Semantic review has no filesystem tools and receives neither group identity nor
the correspondence map. Findings remain provisional until examined against real
evidence. Review calls are recorded separately from run-stage cost. Full private
repositories are needed for recomputing metrics and training reproduction;
public text extracts intentionally omit labels, datasets, models and predictions.

The existing `Task.audit_policy=deterministic_ablation` is the treatment switch.
This study reused it and added matched role envelopes and a complete evaluation
facility; it did not reimplement the Validator or silently turn acceptance into
a substitute model review. The code-only scientific diff is
[scientific-code.patch](scientific-code.patch).
