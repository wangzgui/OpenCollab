# C1 review: design questions and constraints

These notes describe verified mechanisms and design trade-offs, not a production patch.

## Is this normal asyncio cancellation?

Cancellation interrupting an await is normal. Python does not promise that arbitrary asynchronous resource cleanup survives Task.cancel(). The reported framework problem is narrower: close_session_resources itself cancels the close waiter when its bounded wait expires, and the owned close has no retained continuation through the framework's public retry path.

The helper correctly returns False in the reproduction; this is not a claim of a false successful helper result. The additional issue is that releasing the test gate and invoking close again does not complete the interrupted operation. Session remembers the external cancellation as a sticky close error, while the native client returns early after its start latch. The same underlying third-party client state can already be closed.

A framework may choose explicit incomplete cleanup rather than automatic recovery, but should make ownership and the remaining recovery path clear. The Issue asks maintainers to assess that contract; it does not claim Python's cancellation model is wrong.

References: [Python shield and cancellation](https://docs.python.org/3.11/library/asyncio-task.html#shielding-from-cancellation), [AnyIO cancellation and shielding](https://anyio.readthedocs.io/en/stable/cancellation.html). Tests use Python 3.11.14 and the dependency versions in environment.json.

## Three cancellation origins

| Origin | What the review controls | Required distinction |
|---|---|---|
| External caller | Explicit cancellation of the waiter after transport-close entry | Caller receives cancellation; that cancellation need not be a permanent transport failure |
| Cleanup deadline | close_session_resources cancels its pending child close after timeout | False/incomplete cleanup is legitimate; losing its sole continuation is the concern |
| Transport-originated | Provider.close raises a known CancelledError without Task.cancel | Existing Session tests intentionally preserve that exact error object and avoid double close |

Exception type alone does not determine origin. Do not erase every CancelledError or reuse one waiter's cancellation as the outcome of the physical close.

## Why not reset flags?

The Session latch also prevents duplicate reference release. Simply resetting it can decrement shared-owner counts again or permit snapshots after logical ownership has ended. It is not intrinsically incorrect to mark a Session's reference released before the last transport has closed.

Resetting the two framework flags is also insufficient: native httpx has already changed its state to CLOSED before awaiting transport/proxy shutdown. The explicit reset diagnostic clears both framework latches and the cached Session error; retry then returns without closing the synthetic resource. A state model must distinguish release requested, operation pending, completed and failed.

## Why not just lock?

A lock serializes waiters. It does not stop cancellation inside the coroutine holding the lock. PR281's close lock handles a real concurrent-return problem but its cancellation path still needs separate treatment. A direct same-task lock diagnostic does not repair the reproduction.

## Does each layer need a separate close Task?

Both public entry points need a coherent cancellation contract:
- Native clients can be closed without a Session.
- Sessions may own non-native providers.
- Session reference release, attached-runtime shutdown and observers have lifecycle duties beyond closing one native transport.

This does not mandate two independent physical close owners. A shared client-level owner plus suitable Session bookkeeping may suffice for native clients; other implementations can expose a settlement handle or central supervisor. The Issue should leave that choice open. There must be one well-defined owner for a physical close, not duplicate transport closes for snapshots.

## Does shield leak tasks?

Shield is not an ownership registry. A named/retained Task, terminal result consumption and an explicit lifecycle boundary are needed. The event loop's weak task references are not a cleanup policy. Preserve strong ownership while pending, remove it after settlement and make pending state observable.

The archived V2 is only a runtime prototype. A controlled hanging-provider case shows the waiter can be cancelled and a second bounded wait can return incomplete while the owner remains alive; releasing the gate then allows completion. This is not proof of safe behavior for an operation that literally never finishes.

## What if close never finishes?

A bounded public wait and guaranteed total cleanup cannot both be promised for an arbitrary uncooperative provider. Record incomplete cleanup, retain/hand off ownership, limit further admissions or registry growth and support transport-specific abort only if the provider defines one. Do not fabricate cleanup completion. Process teardown and operator recovery require explicit policy.

The existing await_owned_operation helper can wait for an owner through cancellation. Blindly replacing close with that helper may violate bounded shutdown if the operation never settles. An eventual close owner and a bounded waiter must be designed separately.

## Exception identity and accounting

Python cancellation does not promise one exception identity across independent waiters. OpenCollab's existing provider-originated-close test does explicitly require the original error object. The first prototype broke that contract; the revised archived V2 preserves the error as the owner outcome rather than relying on a cancelled Task to replay the same object.

Shared references must be released once. Late Provider usage must settle through the existing accounting/persistence owner before transport/environment release. Observer cleanup events must follow actual lifecycle settlement, and failures remain diagnostic. The selected existing suites cover several such controls; passing them is not a complete SDK, persistence or environment-release proof.

## Recommended Issue scope

Use one Issue for the owned-Session cleanup path and its native-client chain. Make the framework cleanup deadline the primary trigger; include direct-client retry as supporting diagnosis. Do not combine C2/C3/C4 or the Schema/RunControl feature request. If maintainers want separate client policy work, split it after feedback.

Do not attribute historical EDMA connection failures or Token spending to C1: that causal link has not been established. No security exploit or production incidence claim is made.
