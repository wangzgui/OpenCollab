# Draft only — not submitted upstream

Suggested title: Cleanup timeout interrupts model close, and a later close cannot finish it

## What happened?

An owned Session's model close can be interrupted by OpenCollab's own bounded cleanup helper. Once the close is cancelled, releasing the underlying close gate and calling Session.aclose() again does not finish it.

The reproduction uses a real Session → LLMClient → OpenAI SDK → httpx chain, with a cancellable MockTransport holding a synthetic file. It makes no model request. close_session_resources correctly returns False; the concern is the lost continuation after that incomplete cleanup, not a false successful helper result.

On retry:
- Session.aclose() rethrows the cached CancelledError.
- Direct LLMClient.close() returns without completing the interrupted transport.
- The synthetic resource is still open until the probe explicitly cleans it up.

I would expect incomplete cleanup to retain a way to settle the owned close, or expose an explicit recovery contract. Ordinary caller cancellation should still propagate.

## Steps to reproduce

Use a compatible OpenCollab environment on Linux/WSL. Save [reproduce_close.py](https://github.com/wangzgui/OpenCollab/blob/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/c1-review-20261203/reproduce_close.py), then point PYTHONPATH at the source checkout:

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger cleanup
```

The script uses asyncio.Event to wait until transport close has entered, then lets the framework helper's 20 ms cleanup deadline cancel the pending close. It releases the gate, retries Session.aclose(), prints the observation and manually cleans the synthetic resource. Exit 1 means the desired cleanup assertion remains violated.

Relevant output:

```json
{
  "first_close": {"returned": false},
  "second_close": {"raised": "CancelledError", "message": ""},
  "resource_closed_after_retry": false,
  "events": ["transport_close_enter", "transport_close_interrupted"],
  "model_requests": 0
}
```

Normal-close control:

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger normal
```

This exits 0 with the resource closed. --trigger caller reproduces explicit waiter cancellation. --entry client --trigger caller provides the direct-client diagnostic.

## Scope and source

Confirmed on main 0d041faca476124d27f9e1d8ce9090decbfc166b and PR281 heads fb19c2d3af8bf202366bec20787c6a6a073b9900 and d156b5d01c8866c525cb170d56b454ce6e18b032. Each minimal scenario was independently run three times per tree.

Relevant code:
- application/session.py, Session.aclose: per-Session ownership-release latch and sticky close exception.
- adapters/llm/client.py, LLMClient.close: native-client start latch before awaited SDK closure.
- application/session_lifecycle.py, close_session_resources: cancellation of pending close tasks after bounded waiting.

PR281's lock serializes Session close waiters, but does not preserve a close operation cancelled while holding that lock. PR257's shared ownership and transport-originated exception identity behavior must remain intact.

A supplementary [loopback probe](https://github.com/wangzgui/OpenCollab/blob/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/c1-review-20261203/loopback_close.py) uses AsyncHTTPTransport and a real TCP socket, inserting an explicit gate at AnyIOStream.aclose. After cancellation/retry, httpx reports closed while that socket remains open. The ungated normal control closes it. This is controlled scheduling evidence, not an uninstrumented production incident or a claim about every default transport shutdown.

## Possible direction

Could the bounded cleanup wait stop waiting without destroying the sole owned close, or offer a recoverable settlement handle? A lock or resetting framework flags alone is insufficient; the underlying httpx client can already be marked closed.

I am not proposing to suppress cancellation or requiring one specific Task design. Keep shared-reference release idempotent, distinguish external waiter cancellation from a transport's own close failure, preserve existing exception identity where contracted, and make indefinitely pending cleanup bounded and observable.

A local retained-owner prototype and selected regression results are [supporting material](https://github.com/wangzgui/OpenCollab/blob/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/c1-review-20261203/verification-results.json), not a production-ready patch. No historical EDMA outage, security impact or production frequency is attributed to this reproduction.

## Orchestration mode

Other / not sure — Session/native-client lifecycle and shared cleanup helper.

## Interface

Python SDK.

## Model & provider

No inference. Offline native OpenAI-compatible client with MockTransport; no real API credential.

## OpenCollab version / commit

0.9.6; exact source SHAs above. Python 3.11.14, openai 2.36.0, httpx 0.28.1, httpcore 1.0.9, AnyIO 4.13.0.
