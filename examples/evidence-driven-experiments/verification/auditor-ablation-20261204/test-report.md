# Verification scope

No production C1 code or old EDMA-5 result/ledger was changed.

| Executed scope | Actual result | Evidence |
|---|---|---|
| Complete EDMA application suite at scientific source freeze | 129 passed, 0 skipped | [JUnit](tests/application-regression.xml) |
| Later incremental-ledger supplement | 2 passed | [JUnit](tests/ledger-tests.xml) |
| Post-hoc tooling at final packet/capture behavior | 7 passed | [JUnit](tests/posthoc-packet-final.xml) |
| Intermediate focused selection | 14 passed, overlapping above | [JUnit](tests/focused-fourteen.xml) |
| Earlier post-hoc capture import | 3 failed, 4 passed; dependency assumption corrected | [Failed JUnit](tests/posthoc-import-failure.xml) |
| Corrected capture checks | 7 passed | [JUnit](tests/posthoc-capture-corrected.xml) |
| Whole-repository Ruff | passed | Recorded command: `python -m ruff check .` |
| import-linter | 4 contracts kept, 0 broken; 309 files, 2,109 dependencies | `lint-imports` |
| deptry | passed, 253 files scanned | `deptry .` |
| Frozen runtime provenance | 247 tracked package files match original Git tree | [Manifest](manifests/framework-runtime-verification.json) |
| Formal role/input integrity | 30 cells checked, audit cap 40K/research cap 60K; No-Audit reviewer usage zero | [Manifest](manifests/integrity-checkpoint.json) |
| Independent selected-program training/CV reproduction | 25/25 match | [Results](analysis/results.csv) and [reproduction folders](reproductions/) |
| Explicit semantic/numeric case probes | four examples asserted | [Case evidence](analysis/case-forensics.json) |

The distinct application test union is **129 + 2 + 7 = 138**. It is not the sum
of every XML invocation, nor a claim that all 138 ran in one invocation. The
initial 129 includes the first six ablation cases. Later focused executions
overlap with the original and supplement collections.

The intermediate failure came from an attempted `jsonschema` import unavailable
in the locked environment. It occurred before any post-hoc model request. The
capture now reuses OpenCollab's existing schema validator; no new dependency was
installed and no assertion was removed. Its failure evidence remains archived.

Offline Workflow tests use the real SDK with scripted responses and restricted
Docker tests; they are not presented as live model behavior. The real Smoke and
formal records are separately indexed. Four Smoke attempts remain, including an
unknown connection request and a failed small audit grant.

Training reproduction reruns selected source and the original validation/CV
protocol under Docker. Saved Holdout predictions are independently aligned and
rescored; full LLM replay and byte-identical final-model reconstruction are not
claimed. Five undelivered formal cells remain failures rather than reproduction
passes. All 30 post-hoc semantic attempts ended, but only nine had accepted
submissions; outer Workflow `completed` is not a passing review.

The OpenCollab-wide pytest suite was not rerun. This application study does not
resolve historical full-suite C1 failures/timeouts or imply upstream merge
readiness. Original scientific records and the historical ledger remain intact.
