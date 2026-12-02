# EDMA-5 final resource analysis

All 30 scheduled cells finished. No new model requests are running or scheduled.
The 6.2M authorization comprised 200K compatibility plus 6M formal; historical
V0.1/V0.2 Air ledgers remain separate and unchanged.

| Scope | Measured input | Measured output | Measured total | Unknown reserve | Accounted total |
|---|---:|---:|---:|---:|---:|
| compatibility | 110,738 | 7,125 | 117,863 | 0 | 117,863 |
| formal | 2,536,057 | 95,874 | 2,631,931 | 33,880 | 2,665,811 |
| all | 2,646,795 | 102,999 | 2,749,794 | 33,880 | 2,783,674 |

There were 530 requests including compatibility: 527 with measured usage and
three with user-approved retained reservations. Unknown usage is not zero or
invented measured usage. Cache creation and actual package/cash deductions stay
unknown. Formal measured cache read is 453,709; reported reasoning is zero on all
473 measured formal calls. Known-call list-price estimate is CNY 2.460712 formal,
CNY 2.583057 including compatibility, using the model-specific official tiers.
For these measured requests (<32K input), input/output/cache rates are CNY
1/3/0.2 per million: [official pricing](https://docs.bigmodel.cn/cn/guide/start/pricing.md).
Unknown requests have no measured cost estimate. At the configured maximum
output tier, their 33,880-token reservation corresponds to a conservative
CNY 0.203280 accounting ceiling estimate, not a bill or guaranteed exact usage.

Single/Multi accounted totals are 1,669,469 / 996,342, with 37 / 36 accepted
experiments. Their summed run wall times are 2,785.33 / 2,194.97 seconds. Failed
runs are included; tokens/accepted experiment are 45,120.78 / 27,676.17.
Matched successful-pair results and complete descriptive statistics are in
`edma5/final-results/`. Do not interpret cheap failed runs as efficient delivery.

Native context checks are distinguished from actual estimated-length changes:
Single 353 checks/313 changes, Multi 42 checks/0 changes. Role/stage Session files
are 15 / 135; Multi is stage-reset, not three persistent role sessions per run.
Do not call exact duplicate tool characters semantic redundancy tokens.

Audit used 605,475 of Multi's 996,342 accounted tokens. Pipeline.fit seconds
exclude imports, transformations and container overhead; Docker execution and
client request timings are separate in the raw rows. Training reproduction is
not another LLM run and incurred no API tokens.

See [final report](edma5-evaluation.md), [raw accounting](edma5/final-results/accounting-and-context.json),
[final ledger byte archive](edma5/final-ledger/PUBLICATION.json), and
[explicit accounting policy history](edma5/standing-policy-note.md).
The original preparation and pause report is retained in Git at `37effeb1`.
