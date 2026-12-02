# Provider connection pause: partial observations, not a completed benchmark

## Current state

Nine of thirty cells have ended; seven delivered successfully, two failed at the
provider boundary. Eighteen experiments were accepted. All seven selected final
schemes passed independent deterministic Docker metric reproduction. Twenty-one
cells are unstarted. No failed cell was rerun and no scientific configuration,
prompt, model, split, budget per run, worker or acceptance criterion was changed.

T4-r1-multi failed at the Auditor request with APIConnectionError after about
5 seconds. Its 9,986-token request reservation has no measured usage. T5-r1-single
then failed on its first request with APITimeoutError after about 15.74 seconds;
its 13,262-token reservation likewise has no measured usage. Both original run
artifacts and pre-review ledger snapshots retain their original unknown states.

The user explicitly approved retaining each entire reservation as
`user_authorized_unknown`, counting each corresponding cell as infrastructure
failure, and continuing without rerunning it. This is a host accounting review,
not an assertion of measured usage or authenticated console reconciliation.
The original V0.2 bound_unreported console-reconciliation method was not called
with invented observations. No provider response, token usage or cash bill was
fabricated. The first unknown review is separate from the second.

| Accounting quantity | Tokens |
|---|---:|
| Reported measured compatibility usage | 117,863 |
| Reported measured formal usage | 706,025 |
| User-approved unknown reservations | 23,248 |
| Total measured plus retained reservations | 847,136 |
| Cumulative authorization | 6,200,000 |

Actual package deductions and cash charges remain unknown. The failed calls
remain part of resource and reliability results, with missing predictive metrics.
No inference is drawn about agent capability from these connection failures.

## Read-only connection evidence

An unauthenticated official models GET returned HTTP 401. That establishes
reachability for that request, not health of inference calls. Six additional
unauthenticated HTTPX probes (GET models and empty-body POST chat/completions)
made no model inference and sent no credential. Three failed during TLS before
request headers were sent; three reached HTTP 401. Their trace event names and
timings are retained in `unauthenticated-network-diagnostic.json`.

The active local Mihomo runtime was in global mode, and the official host
resolved to 198.18.0.77. This is consistent with a local Fake-IP proxy path:
[Mihomo DNS documentation](https://github.com/MetaCubeX/Meta-Docs/blob/main/docs/config/dns/index.md),
[IANA special-purpose address registry](https://www.iana.org/assignments/iana-ipv4-special-registry).
These observations do not establish whether the ultimate cause is the local
proxy, upstream network, or provider edge. They do not establish an OpenCollab
defect. No TLS verification was disabled.

## Network settings were not changed

The user initially approved investigating an official-domain direct exception,
then approved temporary rule mode after learning the client only exposes
global/rule controls. Before any setting was applied, the user asked why changing
the network was relevant. The controller was checked again using read-only GET:
it remains **global**. No PATCH/PUT was sent, no proxy configuration was written,
and no network mode, DNS or certificate setting was changed. No restoration is
needed. Settings remain preserved while model requests are paused.

Local inspection included some unrelated, inactive client's metadata before the
actual client was identified; no such configuration was modified or published.
Proxy credentials, full proxy profiles, selected node names, account details and
GUI screenshots are excluded from public evidence.

The completed results and failures are being archived. Further real requests
remain paused until the connection path is resolved; budget has not run out.
