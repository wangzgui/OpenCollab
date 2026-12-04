# Cleanup timeout can interrupt an owned native model close with no reliable retry

## What happened?

OpenCollab's bounded cleanup can cancel an owned Session's model close before
the underlying transport finishes. Releasing the close gate and calling the
public close method again does not finish the interrupted operation.

This is not a complaint about ordinary asyncio cancellation. The concern is that
the framework cancels the only close operation, while its ownership/start latches
prevent a later public call from completing it. `close_session_resources()`
correctly returns `False`; it does not incorrectly report successful cleanup.

**Actual behavior:** after the helper's deadline, `Session.aclose()` rethrows its
cached `CancelledError`. Direct `LLMClient.close()` instead returns without
finishing the transport close. The controlled resource remains open until the
probe manually cleans it up.

**Expected behavior:** incomplete cleanup retains a reliable way to settle the
owned close while the event loop remains alive. Cancelling a caller should still
cancel that caller's wait. Transport-originated close errors and exactly-once
shared-reference release must remain distinguishable and preserved.

## Steps to reproduce

Use an OpenCollab development environment. Download the standalone
[reproduction](https://github.com/wangzgui/OpenCollab/blob/5ccac7ccf75708093d95447ded1cee9bce8f90b1/examples/evidence-driven-experiments/verification/c1-review-20261203/reproduce_close.py).
It constructs a native Session
and LLMClient, the real OpenAI SDK and httpx, and a cancellable MockTransport
holding a synthetic file. It never sends a model request or requires a real key.

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger cleanup
```

An `asyncio.Event` confirms that transport close has started. The framework's
20 ms cleanup deadline cancels the wait. The probe then releases the gate and
retries `Session.aclose()`.

Relevant output on unmodified main:

```json
{
  "first_close": {"returned": false},
  "second_close": {"raised": "CancelledError", "message": ""},
  "resource_closed_after_retry": false,
  "events": ["transport_close_enter", "transport_close_interrupted"],
  "model_requests": 0
}
```

Exit 1 indicates the desired resource-close assertion failed. JSON records the
state before the probe's `finally` block manually closes its synthetic resource;
the JSON is printed after that cleanup. The normal-close control exits 0:

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger normal
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry client --trigger caller
```

The second command is a separate direct-client cancellation diagnostic and
exits 1 on the original version. `--entry session --trigger caller` tests an
explicit caller cancellation instead of the framework deadline.

## Evidence, scope and likely cause

The same probes reproduce on main `0d041faca476124d27f9e1d8ce9090decbfc166b`
and open draft PR #281 at `940973386f1dc875f153b312028c4a0ce9743d9e`.
Each scenario was independently repeated three times. Normal-close controls
succeed on both trees. Raw observations and the comparison runner accompany
this draft.

The relevant paths are:

- `application/session_lifecycle.py::close_session_resources`: bounded wait,
  then cancellation of pending close tasks.
- `application/session.py::Session.aclose`: reference-release latch and cached
  close error, set before the awaited physical close completes.
- `adapters/llm/client.py::LLMClient.close`: native-client close-start latch
  causes subsequent calls to return.

The Session latch is also a reference-counting guard; resetting it would risk
releasing a shared reference twice. Resetting both framework latches is not a
complete recovery contract either: httpx can already have marked its client
closed before awaiting its transport.

PR #257 established shared model lifetime and retained provider error identity.
PR #280 concerns request admission and cancellation, rather than this close
continuation. PR #281 adds a Session close lock and broader lifecycle changes,
but the awaited close remains interruptible at the inspected head. Its public
discussion and code were checked rather than inferred from its title. No
dedicated duplicate was found in the recorded searches; this is a dated search
result, not a claim that no related work can exist.

A supplementary [local TCP probe](https://github.com/wangzgui/OpenCollab/blob/5ccac7ccf75708093d95447ded1cee9bce8f90b1/examples/evidence-driven-experiments/verification/c1-review-20261203/loopback_close.py)
uses `AsyncHTTPTransport` and a real keep-alive socket. An explicit Event gate
in `AnyIOStream.aclose` produces an open socket after cancel/retry; the ungated
control closes it. This is fault scheduling evidence, not an estimate of
uninstrumented production frequency or a claim about every transport.

There is no claimed security impact, and no historical EDMA Provider outage or
Token cost is attributed to C1. An indefinitely blocked provider and event-loop
termination still require an explicit lifecycle policy; no generic fix can
guarantee physical release after either condition.

## Possible improvement

Please retain close ownership separately from individual waiters, or expose an
equivalent recoverable settlement contract. A lock alone does not protect the
operation from cancellation. Preserve caller cancellation, provider-originated
errors, concurrent-waiter behavior and shared-reference idempotence. Higher-level
cleanup must distinguish execution tasks it can abort from transport closure it
should continue observing.

A focused [production candidate](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9),
regression tests and Before/After evidence are available in the accompanying fork.
They are supporting review material, not a
requirement to adopt one particular implementation or a claim of upstream approval.

One compatibility constraint emerged during validation: existing custom ports may
use cancellation to finish their close. Preserving native close continuation must
not silently remove that signal from legacy ports. The candidate explicitly
distinguishes their policies; the original cancellation-completion tests remain
unchanged.

## Orchestration mode

Other / not sure — Session/native-client lifetime and the shared cleanup helper.

## Interface

Python SDK.

## Model & provider

No inference. Native OpenAI-compatible client with controlled local transport;
no real model credential or external network request.

## OpenCollab version / commit

OpenCollab 0.9.6; exact commits above. Linux/WSL, Python 3.11.14,
openai 2.36.0, httpx 0.28.1, httpcore 1.0.9, AnyIO 4.13.0.

## Relevant logs

See the JSON excerpt above and the raw evidence index in this package.

## Final recheck — 4 December 2026

The exact inspected heads and all 63 observations are in [the final closure evidence](https://github.com/wangzgui/OpenCollab/tree/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/final-closure-20261204). Seven scenarios were run three times per source. Both current main and PR281 retain the four interrupted-close failures and pass the three ordinary-close controls; the production candidate passes all 21 observations. Its focused regression passes 122 tests. No new core change was made in this recheck. This is not a claim of full green CI or a tested production port onto PR281. Previous broad failures/timeouts remain archived. No dedicated duplicate was located by the recorded searches; check again before publication.
