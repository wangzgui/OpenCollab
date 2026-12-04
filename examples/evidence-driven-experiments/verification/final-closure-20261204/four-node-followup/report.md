# Four-node Before/After follow-up

All four requested nodes passed once on each exact source (8 fresh pytest processes,
8 JUnit passes, zero failures/skips/timeouts). See the [Chinese report](report.zh-CN.md),
[summary](summary.json), [environment](raw-results/manifest.json) and [per-run records](raw-results/results.json).
Before is 0d041faca476124d27f9e1d8ce9090decbfc166b; After is c2be613124529c093b9693e1b63e53c387c8a3a9.
The test files are identical and the same interpreter, dependencies and subprocess environment
were used sequentially in isolated sources. No production code or assertions changed.
Historical baseline passes for True-branch/True-source are linked, not overwritten.
No regression was reproduced in these four pairs; this does not prove absence of timing-sensitive
defects or make the historical full-suite failures green. No paid inference, EDMA rerun, new Issue or PR.
