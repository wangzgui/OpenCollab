# Infrastructure replacement evidence

[English report](../edma5-infrastructure-replacement.md) ·
[Chinese report](../edma5-infrastructure-replacement.zh-CN.md) ·
[Execution/reproduction](../../docs/edma5-infrastructure-replacement.md).

- `manifests/`: initial authorized batch, corrected proposal and separately
  authorized corrected batch. The original 30-cell manifest stays in its
  original location and is referenced by SHA-256.
- `analysis/A-original/`: original 30 observations with derived diagnostics;
  `analysis/original-results-unmodified.jsonl` retains the original source bytes.
- `analysis/B-infrastructure-adjusted/`: 27 original delivered cells plus the
  three corrected identities, with actual IDs preserved.
- `analysis/C-full-operational/`: all 36 independent records, including the
  original three Provider failures and three zero-request harness failures.
- `analysis/sensitivity.json`: task means, sample SDs, paired wins and token
  sensitivity. No prediction metric is pooled across different tasks.
- `analysis/resource-ledger-summary.json`: measured usage, unknown reservations,
  reasoning/cache coverage, costs and retained study history.
- `evidence-index.json`: references all 36 publication manifests and explicitly
  marks which records enter the adjusted view. The original index is unchanged.
- `ledger-and-preservation/`: before/after ledgers and hashes of all 5,096
  original private files. `PUBLICATION.json` describes lossless byte parts.
- `initial-events.jsonl` and `corrected-events.jsonl`: separate execution histories.
- `semantic-audit-case-review.json`: manually checkable claim/metric mismatches;
  this is not a synthetic audit benchmark or a population accuracy estimate.
- `full-docker-regression.xml`: 123 tests passed, zero skipped. Other XML files
  retain intermediate checks, including the earlier 107-passed/16-skipped run;
  the skipped run is not presented as enabled Docker verification.
- `initial-failed-harness.py.txt`: exact first executed host harness, including
  the defective funding facade. `executed-harness.py.txt` is the exact corrected
  execution source before style-only formatting. Hashes match run metadata.
- Protected launchers and preservation/report/archive helpers are text records,
  not Agent tools. No real credential is contained in them.

The six new publication extracts live in
`../live-edma5-infrastructure-replacement/`. Full private repositories retain
data, labels, models and reproduction outputs locally. Public extracts exclude
those inputs/binaries and cannot replace complete private training archives.

The additional user authorization permitted the three corrected attempts after
the host startup failure. It did not increase the 600K incremental or 6.2M
cumulative token limits. There are no remaining authorized scheduled calls.
