# 实验记录与改进说明

本目录为导师阅读用的精简交付件，来源固定于 `3597b32cd4d174cd0c15b14e3aea3e9204a21286`。三份 PDF 为已有报告的阅读版，源 Markdown、日志、失败记录及账本仍在原处；本轮未运行实验或模型 API。GitHub 源链接在 2026-12-04（北京时间）均已实际检查可访问。

| 交付件 | 内容与边界 |
|---|---|
| [01-EDMA-5单多智能体对照实验.pdf](01-EDMA-5单多智能体对照实验.pdf) | 原始 30 次 Single/Multi 正式运行；目的、五任务、条件、结果、成本、失败与局限；不将事后补偿混入主统计。 |
| [02-C1问题定位与改进验证.pdf](02-C1问题定位与改进验证.pdf) | C1 调用链、零外部 API 复现、生产候选、63 次观察、122 项专项测试及四节点补充验证；历史全量回归仍未全绿。 |
| [03-Auditor角色消融实验.pdf](03-Auditor角色消融实验.pdf) | 30 次全新 Full/No-Audit 运行；100K 隔离预算、成本、S1-S4 案例与仅 9/30 有效语义复核的局限。 |
| [EDMA-5-30次原始结果.csv](data/EDMA-5-30次原始结果.csv) | 原样复制原始主实验 30 行、完整列和精度，包含三次 Provider 失败。 |
| [Auditor消融-30次原始结果.csv](data/Auditor消融-30次原始结果.csv) | 原样复制角色消融 30 行，包含五次未交付；不与主实验合并。 |

## 完整证据、协议和复现入口

- [EDMA-5 正式中文报告](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/edma5-evaluation.zh-CN.md)
- [EDMA-5 原始 CSV](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/edma5/final-results/results.csv)
- [EDMA-5 冻结实验协议](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/docs/edma5-experimental-protocol.md)
- [EDMA-5 证据索引](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/live-edma5-formal/index.json)
- [EDMA-5 失败分析](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/edma5-failure-analysis.md)
- [EDMA-5 资源分析](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/edma5-resource-analysis.md)
- [C1 最终复核报告](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/final-closure-20261204/c1-final-review.zh-CN.md)
- [C1 验证与复现入口](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/final-closure-20261204/README.md)
- [C1 最小复现代码](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/c1-review-20261203/reproduce_close.py)
- [C1 定点验证清单](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/final-closure-20261204/validation-summary.json)
- [C1 四节点补充验证](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/final-closure-20261204/four-node-followup/report.zh-CN.md)
- [C1 性能与历史回归记录](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/c1-fix-20261203/results.json)
- [C1 生产补丁](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9)
- [C1 修复分支](https://github.com/wangzgui/OpenCollab/tree/fix/c1-owned-model-close)
- [上游 Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)
- [Auditor 消融中文报告](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/auditor-ablation-20261204/report.zh-CN.md)
- [Auditor 消融原始 CSV](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/auditor-ablation-20261204/analysis/results.csv)
- [Auditor 消融协议](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/docs/auditor-ablation-protocol.md)
- [Auditor 消融证据与复现入口](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/auditor-ablation-20261204/README.md)
- [Auditor 案例取证](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/auditor-ablation-20261204/analysis/case-forensics.json)

补充材料仅提供链接，不重复归档：[信息生命周期调查](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/information-lifecycle-20261204/report.zh-CN.md)；[基础设施补偿分析](https://github.com/wangzgui/OpenCollab/blob/3597b32cd4d174cd0c15b14e3aea3e9204a21286/examples/evidence-driven-experiments/verification/edma5-infrastructure-replacement.zh-CN.md)。

## 数据完整性

两份 CSV 各 30 条数据记录（不含表头），文件按字节复制，不筛选、不补零、不改序。SHA-256：

- `EDMA-5-30次原始结果.csv`：`5842c25f59552cfd5c74722eeef28aed8213950afb613c4b445b90ac1fbca375`
- `Auditor消融-30次原始结果.csv`：`e43dda24613f55a0f6c95bda48880b871bf6c566dbaa866ecc60862280384679`

## 阅读限制

交付检查：三份 PDF 分别为 5、4、5 页，已逐页检查全部 14 页的中文与表格排版，采用嵌入的中文 TrueType 字体，并以 Poppler 和 PyMuPDF 两种渲染器核验。两份 PDF 附录共覆盖对应的 60 个独立 Run ID；CSV 行数、逐字节一致性及上列 SHA-256 已核对。相对链接和 27 个不同的源材料 GitHub URL 均已检查。此处是材料检查，不是新实验或新一轮 C1 回归。

- 主实验中 Single 的可用任务级 Holdout 均值整体较好，Multi 记账 Token 更低；缺失覆盖与 T4 配对口径会影响胜负，不代表普遍优势。
- 消融中 Full 交付 12/15、No-Audit 13/15，记账 Token 为 844,523 / 339,058，No-Audit 少 59.85%。原生验收条件不同，不能当作共同科研真值；缺失 assessment 的降级记录不等于错误检出。没有观察到确认且修复的实质科研问题，不证明 Auditor 普遍无效。
- 五任务、每组三次、小样本和固定划分；消融 T5 覆盖不足，最终 25 个模型均为 Linear，语义复核仅 9/30 有效。历史主实验和新消融预算不同，不混合统计。
- C1 专项通过不等于全量回归通过或上游合并就绪。Issue #285 已提交，本次回读为 open、评论 0，等待维护者反馈；没有 PR 创建、合并或上游认可。
- PDF 显示四舍五入后的数字，精度和完整字段以原始 CSV 为准；未知用量保守预留不冒充实测，标价估算不等于现金账单。
