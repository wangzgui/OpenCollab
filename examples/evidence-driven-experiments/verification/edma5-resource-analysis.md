# EDMA-5 compatibility resource accounting

This table preserves compatibility accounting at the preparation freeze.
Subsequent authorization is 200K compatibility plus 6M formal (6.2M cumulative).
At the first-pair infrastructure pause, formal usage is 90,871 and cumulative
usage is 208,734, all 71 physical requests settled. No further call is authorized
by this resource report; see the incident record for the pending recovery review.
The model-specific ledger is independent of V0.1/V0.2 Air histories.

At the later provider-connection pause, measured usage totals 823,888 and two
user-approved unknown reservations total 23,248; accounting consumption is
847,136 of 6.2M. Raw Workflow token counters exclude calls with absent usage;
publication indexes therefore expose measured Workflow counts separately and
leave actual total tokens null for the two affected runs. See
[`provider-connection-pause.md`](edma5/provider-connection-pause.md).

| Scope | Reported tokens |
|---|---:|
| Text/function/tool-round-trip/SDK schema | 685 |
| First Single Smoke, incomplete | 21,997 |
| First Multi Smoke, incomplete | 15,829 |
| Successful Single Smoke | 25,501 |
| Successful Multi Smoke | 21,233 |
| Empty-argument context probe | 5,454 |
| Continued empty-argument probe | 5,335 |
| Indexed context probe, 8 rounds completed | 19,703 |
| Native model-summary component probe | 2,126 |
| **Total** | **117,863** |

There were 54 physical requests, all with settled actual usage: 110,738 input and
7,125 output tokens. No request is pending/unreconciled. Optional unreported
usage remains unknown. The independently authorized compatibility ceiling is
150K, leaving 32,137 tokens unused. The original 50K ceiling and explicit increase
are retained in the ledger; historical usage was not reset.

The known listed-price estimate is **CNY 0.122345**, not a cash invoice or exact
package deduction. Actual confirmed cash and package-consumption fields remain
unknown. Official GLM-4.6V input/output/cache-hit pricing is 1/3/0.2 below 32K input
and 2/6/0.4 at 32K–128K, in CNY per million tokens. The 6-CNY worst output rate
is used for admission. The old Air price configuration is not reused.

The user reported 6M applicable GLM-4.6V package tokens and December 4 expiry,
and separately 1,999,057 generic tokens. The latter are not authorized for automatic
fallback. Exact expiry time and an authenticated fresh balance were not available;
confirmation is explicitly user-reported. The local cutoff is conservatively the
start of December 4. A 24-hour freshness check and in-flight expiry margin apply.
Cash spending is not falsely marked disabled.

The indexed context probe recorded six actual history changes and finished eight
tool rounds. The first two probe designs hit loop protection and are retained.
The standalone native ReadTimeSummarizer used a real model summary rather than
fallback, retaining all three exact synthetic constraint markers. Marker
retention is a narrow lexical check, not proof that arbitrary scientific meaning
is preserved. Neither probe is an Agent-organization comparison or formal task.

The proposed total study cap is 4.8M including all compatibility use, with phase
caps 150K/4.65M. It is not yet authorized. Every new formal pair needs a 400K
reservation; actual unused amounts can support subsequent pairs. The cap does
not guarantee the 6M formal worst case. Unknown usage, insufficient complete-pair
capacity, expiry or infrastructure uncertainty stops new requests.
