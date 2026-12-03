# C1: Issue preparation and production close-continuation fix

This package extends, and does not replace, the [December 3 review](../c1-review-20261203/README.md).
No model API is called and no upstream Issue or PR is submitted.

- [Chinese technical report](report.zh-CN.md)
- [English report](report.md)
- [Final English Issue draft](issue-final.md)
- [English PR draft](pr-draft.md)
- [Ownership design and risks](design.md)
- [Fresh upstream review](upstream-review.md)
- [Machine-readable results](results.json)
- [Source and command manifest](manifest.json)
- [Production-only diff](production.patch)
- [Raw evidence index](raw-results/index.json)

## Reproduce the original behavior

In a compatible OpenCollab development environment, use the existing standalone
probe without changing it:

```bash
PYTHONPATH=/path/to/before python ../c1-review-20261203/reproduce_close.py --entry session --trigger cleanup
PYTHONPATH=/path/to/after python ../c1-review-20261203/reproduce_close.py --entry session --trigger cleanup
```

The original exits 1 with its synthetic resource still open at the observation
point; the fixed tree exits 0 after retry completes closure. Both probes manually
clean up before their process exits. The same script supports `--trigger caller`,
`--trigger normal`, and the direct `--entry client` interface. No real credential,
dataset, sklearn, Docker or model request is needed.

The native Socket probe uses only localhost and an explicit close gate:

```bash
PYTHONPATH=/path/to/after python ../c1-review-20261203/loopback_close.py
```

## Repeat identical comparisons

```bash
python run_comparison.py --source before=/path/to/before --source after=/path/to/after --output /tmp/c1-comparison
PYTHONPATH=/path/to/after python measure_close.py
```

The runner performs seven scenarios three times per source and preserves both
standard output and errors. Original failures are expected observations, not
relabelled successful regression tests. `measure_close.py` is a small native-client
MockTransport benchmark with tracemalloc enabled, not network throughput or RSS.

## Production regression checks

From the production-only source checkout:

```bash
uv sync --locked --extra dev
uv run pytest -q tests/runtime/test_owned_model_close.py tests/interfaces/test_sdk_model_close_ownership.py
uv run pytest -q tests/agents/test_session_snapshot_model_lifetime.py tests/runtime/test_cancelled_provider_usage.py tests/interfaces/test_sdk_run_control_cleanup.py tests/runtime/test_summary_client_close_accounting.py tests/runtime/test_session_lifecycle.py tests/agents/test_agent_runtime.py
uv run ruff check .
uv run lint-imports
uv run deptry .
uv run pytest -q
```

Use the exact outcomes and limitations in the report; these commands are
reproduction instructions, not a claim that every command passed everywhere.
The production-only branch isolates the core change from EDMA development and
evidence commits. Review the Issue and PR drafts before any upstream publication.

## Large raw files

The raw index records each original relative name and its constituent parts.
For a split entry, concatenate the listed parts in order as bytes to reconstruct
the exact published file. The index distinguishes its digest from the local
original digest when credential-like material from general-suite secret-scanner
fixtures was redacted. Full originals remain local; redaction does not change
test outcomes. Ordinary Git hygiene limits apply to each published file; complete
logs/XML are split rather than truncated. Diagnostic `*-failures.json` summaries
can be abbreviated; the corresponding full logs/XML remain separately indexed.
