# C1 focused review and independent reproduction

Start with [Chinese technical review](report.zh-CN.md), [English summary](report.md), [Issue draft](issue-draft.md), [upstream duplicate review](upstream-review.md) and [design constraints](design-review.md).

## Minimal reproduction

The independent [reproduce_close.py](reproduce_close.py) requires an existing compatible OpenCollab runtime on Linux/WSL, including its openai/httpx dependencies. It needs no pytest, dataset, Docker, external network or real API credential. The placeholder credential is only used in an offline client whose MockTransport forbids model requests.

Pin the source version and set PYTHONPATH explicitly so an unrelated installed version is not tested:

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger cleanup
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger caller
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry client --trigger caller
```

On the tested unmodified versions these exit 1: the observation before manual cleanup says resource_closed_after_retry=false. The framework helper correctly returns False for the cleanup-deadline case; retry then raises the cached Session cancellation. Direct-client retry returns without closing the resource.

Controls:

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger normal
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry client --trigger normal
```

Both exit 0 with the synthetic resource closed. --entry client --trigger cleanup is rejected because close_session_resources is a Session helper. Every scenario cleans its synthetic file in finally. The JSON captures the state before that manual cleanup; the actual print happens after finally has completed.

## Native loopback supplement

```bash
PYTHONPATH=/path/to/OpenCollab python loopback_close.py
PYTHONPATH=/path/to/OpenCollab python loopback_close.py --normal
```

The first command injects an Event gate at the real AnyIOStream.aclose and cancels the waiter; it exits 1 with a real native Socket FD still open after retry. --normal uses ordinary AsyncHTTPTransport with no gate/cancellation and exits 0. Only a GET /probe to 127.0.0.1 is issued. This is controlled timing evidence, not a production-frequency claim. The temporary client's trust_env=False does not change any OS proxy setting.

## Versions and verification

Actual source samples:
- main 0d041faca476124d27f9e1d8ce9090decbfc166b.
- PR281 fb19c2d3af8bf202366bec20787c6a6a073b9900.
- PR281 d156b5d01c8866c525cb170d56b454ce6e18b032, fetched after it advanced during review.

Python 3.11.14; openai 2.36.0, httpx 0.28.1, httpcore 1.0.9, AnyIO 4.13.0. [Environment](environment.json), [source verification](source-verification.json), [source locations](source-map.json).

[verification-results.json](verification-results.json) and [run-manifest.json](run-manifest.json) index 69 subprocess units, preserving old/new PR runs separately. Raw stdout, stderr and XML remain under raw-results. There are 57 standalone observations and 12 pytest runs; these are deterministic checks, not independent LLM study samples.

## Optional diagnostic matrix and archived prototype

test_c1_semantics.py requires pytest/pytest-asyncio. The primary desired-behavior cases fail on unmodified sources; reset-latch and lock diagnostics intentionally demonstrate insufficient interventions. The hanging-owner control explicitly reuses the archived V2 from the sibling deep-source-audit package. Download the full fork if running this optional matrix; the minimal script above is independent of it.

From this directory, with the exact framework tree on PYTHONPATH:

```bash
PYTHONPATH=/path/to/OpenCollab python -m pytest test_c1_semantics.py -q
```

Expect 3 failed / 7 passed on the tested unmodified trees. This matrix is not an all-green CI suite. The V2 comparison selects only the native desired-behavior/error-identity tests and the existing lifecycle, late-usage and observer-cleanup suites, with the old prototype explicitly loaded.

The prototype is supporting evidence, not a production patch. Earlier V1 identity regression and all previous audit files remain in the sibling package.

## Boundaries

No real model, study rerun, production core edit, upstream Issue/PR or OS network change is part of this work. The user authorized syncing this new evidence directory to the existing fork branch. A final upstream submission still requires user review and a fresh duplicate check.
