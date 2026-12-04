# Auditor ablation evidence — 4 December 2026

This study is independent of the original EDMA-5 results and infrastructure
replacements. Those historical records and their ledger are never overwritten.

Completed: 30 new formal runs, 25 deliveries and 25 matching selected-program
training reproductions. No failed formal cell was replayed. The supplementary
semantic review attempted 30 cases but obtained only nine valid submissions;
its unequal coverage cannot establish group scientific error rates.

- [Detailed Chinese report](report.zh-CN.md) · [English report](report.md)
- [Thirty original result rows](analysis/results.csv)
- [Task statistics](analysis/summary_by_task.json) · [Group statistics](analysis/summary_by_organization.json)
- [Blinded review coverage and failures](analysis/posthoc-review-summary.json)
- [Evidence-coded scientific cases](analysis/case-forensics.json)
- [Repeated-training forensics](analysis/retraining-forensics.json)
- [Resource accounting summary](analysis/resource-ledger-summary.json)
- [Verification scope](test-report.md) · [Commands](commands.md)
- [Publication, hashes and byte-part index](publication-index.json)

- [Protocol and safety boundaries](../../docs/auditor-ablation-protocol.md)
- [Immutable formal manifest](manifests/protocol-frozen.json)
- [Historical cohort comparability](manifests/historical-comparability.json)
- [Completed-run evidence index](evidence-index.json)
- [Offline application regression](tests/application-regression.xml)
- [Incremental-ledger checks](tests/ledger-tests.xml)
- [Post-hoc tooling checks](tests/posthoc-tests.xml)

The formal schedule contains 30 NEW paired cells, not historical Full results
mixed with new No-Audit cells. Scientific execution uses the original framework
commit and matched 100K run ceilings with non-transferable 40K audit / 60K
research envelopes. No-Audit has no LLM reviewer or substitute self-review.

Each completed run has a PUBLICATION.json with exact hashes and omissions.
Input CSVs, private labels, prediction CSVs and serialized models are not
published. Public traces and text artifacts are extracts, not executable copies
of complete private repositories. Large text files are split as raw bytes;
concatenate their listed parts in order to reconstruct and verify the SHA-256.

Smoke failures, unknown reservations and formal failures are retained. A full
reservation is conservative accounting, not measured API usage. Completion,
prediction metrics and scientific-review quality must be evaluated separately.
No claim of benefit or statistical significance is predetermined.
