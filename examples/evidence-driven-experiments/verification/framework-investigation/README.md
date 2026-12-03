# Framework investigation evidence

Start with [Chinese report](../framework-investigation.zh-CN.md), [English report](../framework-investigation.md), [selected problem](selected-problem.md) and [draft](issue-draft.md).

No framework or frozen EDMA source was modified. No live model was called and nothing was submitted upstream.

## Reproduction

Use the existing pinned Linux OpenCollab environment (Python 3.11+, framework 0.9.6). No dataset, sklearn training, Docker daemon or API credential is required.

```bash
python reproductions/structured_call_probe.py --output /tmp/structured-probe
python -m pytest tests -q
```

Run from this directory, or provide its full path. The output directory must be new. The injected Provider supplies explicit simulated Usage values. It does not mock a framework function returning None. It exercises native session construction, schema validation, correction, budget admission, cancellation and cleanup.

The historical reader requires private original repositories and writes only its new output directory:

```bash
python reproductions/history_inspect.py --runs /private/edma5/formal-runs --output /tmp/history-inspection
```

## Evidence and limits

- historical-evidence-index.json and impact-summary.json separate three absent-assessment cases from one semantic false alarm.
- source-map.json has immutable source links and exact definition ranges for 20 files.
- upstream-search-results.json retains read-only search metadata and state checks.
- raw-results/probe-001 and agent-run-counterexamples-001 retain the initial 12 + 5 scenarios. Later probe/test results remain separately named.
- raw-results/final-probe-002 is the final 17-scenario run, including public events and Workflow exception records. probe-summary.json is its compact index; final-probe-tests.xml records 18 passed tests.
- raw-results/upstream-targeted-tests.xml: 212 passed, two setup failures because Git is absent from the minimal WSL PATH. These are environment failures, not alleged framework regressions.
- raw-results/historical-snapshot-rerun.xml: the previously flaky historical node independently passed again.
- Public snapshot/journal inspection and a working custom-tool alternative are explicit counterevidence to total information-loss claims.
- resource-preservation.json records zero added paid tokens and the unchanged 3,028,005-token cumulative ledger.

The draft follows the enhancement template. No core implementation, issue, comment or PR is part of this stage.
