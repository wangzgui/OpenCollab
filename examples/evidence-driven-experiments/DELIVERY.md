# 第三章最终交付导航

本页是实验记录与改进说明的统一 **GitHub 证据入口**。项目代码、报告、CSV、原始轨迹和账本沿用既有目录，
课程用链接清单与综合 PDF 在仓库外单独交付，不在此建立课程文件包装层或复制原始数据。

项目：**Evidence-Driven Multi-Agent Experiment System（EDMA）**。
本页按董老师的四项必做要求及角色消融进阶挑战导航；详细结果以链接中的原始报告和记录为准。
最终报告：[中文](FINAL-PROJECT-REPORT.zh-CN.md) / [英文](FINAL-PROJECT-REPORT.md)。本次仅整合文档，不新增研究运行。

## 建议阅读顺序与证据边界

先读 [中文 README](README.zh-CN.md) 和[最终报告](FINAL-PROJECT-REPORT.zh-CN.md)了解系统，再按下表核对研究结果及原始证据。

| 工作 | 报告、协议与结果 | 原始证据和复现 |
|---|---|---|
| EDMA-5 原始主实验 | [正式报告](verification/edma5-evaluation.zh-CN.md)、[200K/run 冻结协议](docs/edma5-experimental-protocol.md)、[30 行原始 CSV](verification/edma5/final-results/results.csv) | [真实运行索引](verification/live-edma5-formal/index.json)、[失败分析](verification/edma5-failure-analysis.md)、[执行与复现入口](docs/edma5-usage.md) |
| C1 问题与框架改进 | [Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)、[最终复核](verification/final-closure-20261204/c1-final-review.zh-CN.md)、[候选生产补丁](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9) | [复现与原始日志](verification/final-closure-20261204/README.md)、[63 次对照](verification/final-closure-20261204/raw-results/comparison/comparison.json)、[122 项专项 JUnit](verification/final-closure-20261204/raw-results/focused.xml)、[四节点补充](verification/final-closure-20261204/four-node-followup/report.zh-CN.md) |
| 独立 Auditor 消融 | [完整报告](verification/auditor-ablation-20261204/report.zh-CN.md)、[100K/run 隔离预算协议](docs/auditor-ablation-protocol.md)、[30 行新运行 CSV](verification/auditor-ablation-20261204/analysis/results.csv) | [证据、代码与复现入口](verification/auditor-ablation-20261204/README.md)、[逐运行索引](verification/auditor-ablation-20261204/evidence-index.json)、[S1-S4 案例](verification/auditor-ablation-20261204/analysis/case-forensics.json) |

[基础设施补偿](verification/edma5-infrastructure-replacement.zh-CN.md)为事后补充，不替代原始主实验可靠性统计；
[信息生命周期调查](verification/information-lifecycle-20261204/report.zh-CN.md)补充架构与证据流，不是新的信息策略对照实验。
主实验与消融预算协议不同，不合并统计；C1 为离线生命周期验证，不是预测性能实验，也未用于此前冻结的科学运行。
补丁专项通过不等于完整回归全绿或上游合并，具体限制见第 4 节。

## 1. 自主设计并完成项目

目标是在预算和可信执行边界内，自动进行连续表格数据科学实验，保留假设、代码、验证与失败证据，研究不同 Agent 组织方式的质量与资源权衡。

Planner 理解数据并提出假设和实验卡；Executor 选择标准流水线或提供受控代码并诊断实现；Auditor 独立审查证据与结论。
Python Controller 调度、管理预算和有限恢复，Validator 重算指标并检查划分、产物及配置；它们不是额外 LLM Agent。
Docker Runner 负责只读输入、隔离输出、无网络与资源限制。多智能体用于分工和独立上下文审查，其收益由实验检验，不由角色数量保证。

输入为 CSV、任务描述、目标列、指标和资源约束，可选测试集、ID、提交模板及分组/时间字段。
输出为 Data Profile、Experiment Card、代码与配置、预测/模型、验证指标、审计、历史记忆和最终报告。
真实 OpenCollab Python Workflow 控制多次实验和有限迭代；运行、安装及命令见下列入口，不需要现场重跑付费实验。

- [英文 README 与运行方式](README.md) / [中文 README](README.zh-CN.md)
- [V0.2 架构、协作和契约](docs/v02-architecture.md) / [模块与数据契约](docs/design.md)
- [第三章最终中文报告](FINAL-PROJECT-REPORT.zh-CN.md)
- [信息生命周期调查](verification/information-lifecycle-20261204/report.zh-CN.md) / [信息流图源](verification/information-lifecycle-20261204/information-flow.mmd)
- [信息机制源码证据索引](verification/information-lifecycle-20261204/source-index.json) / [历史轨迹摘录与计数](verification/information-lifecycle-20261204/trace-facts.json)
- [正式真实运行轨迹与证据索引](verification/live-edma5-formal/index.json)
- [失败分析](verification/edma5-failure-analysis.md)，包含真实失败而非仅成功 Demo。

信息经 Controller 组装为 Experiment Card、结构化状态及产物引用，再进入各独立 Session；Repository/Registry 校验产物身份，Memory Snapshot 保存确定性提取的实验记忆。Auditor 按精确 ID 读取证据，已有按需读取并非语义检索。应用层筛选/结构化记忆与框架单会话 Context Shaping 是不同机制；跨角色生成式摘要、语义检索等尚未实现，也未开展 A/B/C 信息策略对照。

## 2. 用对照实验验证设计

五任务分别为蓝莓产量（常规回归迭代）、马匹健康（小样本与缺失、分组 CV）、机器故障（不平衡与 AUC）、
帕金森监测（受试者隔离泛化）、单车需求（时间泛化）。
Single-Compressed 使用持续单角色 Session，Multi-Full 使用分阶段独立角色 Session。
每任务每组 3 次独立运行，共 **30 次原始运行**；数据、划分、模型、工具、总预算和验收标准受冻结协议约束。

原始结果：27/30 次交付，73 个有效实验，27/27 个有效最终方案通过独立训练指标复现。
Single/Multi 分别为 14/15 与 13/15 交付、37/45 与 36/45 个有效实验机会；记账 Token 为 1,669,469 与 996,342，
累计耗时 2,785.33 与 2,194.97 秒。原始可用预测中，Single 的任务级 Holdout 均值整体更好，Multi 的资源消耗更低。
这不是多智能体普遍优越的证据；缺失预测不填零，失败运行成本保留。

- [英文正式实验报告](verification/edma5-evaluation.md) / [中文正式实验报告](verification/edma5-evaluation.zh-CN.md)
- [30 次原始结果 CSV](verification/edma5/final-results/results.csv)
- [冻结实验协议](docs/edma5-experimental-protocol.md) / [执行命令](docs/edma5-usage.md)
- [失败分析](verification/edma5-failure-analysis.md) / [资源分析](verification/edma5-resource-analysis.md)
- [事后基础设施补偿及敏感性分析](verification/edma5-infrastructure-replacement.zh-CN.md)：与原始可靠性分开，完整保留 36 条运维记录。

调整后 Single 在四任务均值更好，T4 微小反向。五任务、每组三次、固定划分和模型别名的样本与泛化局限均保留；
不能将整体组织方案差异单独归因于 Agent 数量或 Auditor，训练复现也不是 LLM 全流程重跑。

## 3. 定位真实问题并提交 Issue

C1：有界清理中断原生模型关闭后，Session/LLMClient 的关闭状态可能使底层 transport 失去可靠继续关闭路径。
预期是保留可继续完成的资源关闭，同时正常传播调用方取消；实际复现中重试仍未关闭资源。
该问题不等于 asyncio 取消本身有错，也不是安全漏洞或历史 EDMA 连接故障的已证实原因。

- **正式上游反馈：[Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)**，已提交，等待维护者反馈；不把提交当作认可。
- [C1 最终技术复核：源码、版本、环境、边界与 PR 去重](verification/final-closure-20261204/c1-final-review.zh-CN.md)
- [独立 Session / LLMClient 最小复现](verification/c1-review-20261203/reproduce_close.py)
- [真实本地 TCP 复现](verification/c1-review-20261203/loopback_close.py) / [运行说明](verification/c1-review-20261203/README.md)
- [63 条定点观察](verification/final-closure-20261204/raw-results/comparison/comparison.json) / [原始日志目录](verification/final-closure-20261204/raw-results/)
- [最新归档的上游查询与版本](verification/final-closure-20261204/upstream-check.json) / [正式发布与回读记录](verification/final-closure-20261204/issue-publication.md)

复核使用固定 main `0d041fac`、当时 PR281 head `94097338` 和原生 SDK/httpx 的受控传输，不需要付费 API。
PR281 关闭锁没有覆盖所复现的中断点；相关 PR 的共享引用、请求取消、工作区等边界已区分，不仅根据标题排重。

## 4. 实现改进并验证

补丁保留独立关闭 Task，隔离可取消的等待者；共享引用只释放一次，重复/并发关闭等待同一操作，保留资源异常及取消语义。
原生客户端自动支持继续关闭，旧自定义端口显式选择，避免破坏依赖取消完成关闭的既有契约。

- [生产补丁提交 c2be6131](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9)
- [独立生产修复分支](https://github.com/wangzgui/OpenCollab/tree/fix/c1-owned-model-close)
- [生产差异](verification/final-closure-20261204/production.patch) / [修复设计和风险](verification/c1-fix-20261203/design.md)
- [最终定点验证入口](verification/final-closure-20261204/README.md)：63 次观察是七场景×三次×三版本；补丁 21/21 通过。
- [122 项专项与相关测试 JUnit](verification/final-closure-20261204/raw-results/focused.xml)
- **[本轮四节点 Before/After 补充报告](verification/final-closure-20261204/four-node-followup/report.zh-CN.md)**，单独保留每次 stdout、stderr、退出码与 JUnit；不覆盖前述测试。
- [已有性能微基准与历史回归结果](verification/c1-fix-20261203/results.json)

独立关闭增加 Task、内存分配和等待开销；永久挂起关闭仍需运行中的事件循环及上层策略，不提供通用强制释放保证。
四节点补充只解释指定疑点，不能替代全量回归。**完整仓库回归仍未全绿；没有创建 PR、没有 PR 合并，也没有获得上游认可。**

## 5. 进阶挑战：独立 Auditor 角色消融实验

主实验同时改变角色、Session、权限和上下文机制，不能单独解释 Auditor 的增量作用。因此另做 Full / No-Audit：五个原任务，每任务每组独立三次，**30 次新运行**。两组固定 GLM-4.6V、数据/划分、Runner、环境和共同 Validator；100K/run，研究 60K、审计 40K，额度不可转移。No-Audit 只移除独立 LLM Auditor，保留确定性验证，不增加替代自审。

| 指标 | Full | No-Audit |
|---|---:|---:|
| 成功交付 | 12/15 | 13/15 |
| 原生有效实验 / 预定机会 | 26/45 | 41/45 |
| 共享 Validator 通过机会 | 33/45 | 41/45 |
| 记账 Token（含预留） | 844,523 | 339,058 |
| 模型请求 | 189 | 86 |
| 成功方案独立训练复现 | 12/12 | 13/13 |

No-Audit 记账 Token 少 59.85%。原生验收条件不同，不是共同科研真值；历史 EDMA-5 的 200K 共享预算与本次 100K 隔离额度不同，两套结果不合并统计。全部 5 次未交付及成本保留，没有重跑。

- [中文完整实验报告](verification/auditor-ablation-20261204/report.zh-CN.md) / [英文报告](verification/auditor-ablation-20261204/report.md)
- [30 次新运行原始结果 CSV](verification/auditor-ablation-20261204/analysis/results.csv) / [任务级统计](verification/auditor-ablation-20261204/analysis/summary_by_task.json)
- [完整实验协议](docs/auditor-ablation-protocol.md) / [冻结 Manifest](verification/auditor-ablation-20261204/manifests/protocol-frozen.json)
- [证据与代码索引](verification/auditor-ablation-20261204/README.md) / [逐运行证据索引](verification/auditor-ablation-20261204/evidence-index.json)
- [失败与审计案例 S1–S4](verification/auditor-ablation-20261204/analysis/case-forensics.json) / [9 次相同输入重训](verification/auditor-ablation-20261204/analysis/retraining-forensics.json)
- [事后语义复核覆盖及失败](verification/auditor-ablation-20261204/analysis/posthoc-review-summary.json) / [资源与未知预留](verification/auditor-ablation-20261204/analysis/resource-ledger-summary.json)
- [复现命令](verification/auditor-ablation-20261204/commands.md) / [已有测试结果与执行范围](verification/auditor-ablation-20261204/test-report.md)

没有观察到 Auditor 提出、确认并修复的实质科研问题；其直接成本为 470,099 Tokens、98 次请求。41 条审计包含 26 条 PASS 和 15 条缺失 assessment 的程序化降级，后者不是真实检出。S1–S4 保留了变换语义错误、MAE 方向错述、分区错称及 No-Audit 的无信息量特征尝试，不能将其案例数当成完整缺陷率。

结论限于当前实现、模型、任务和可信验证边界：资源及恢复成本明确，科研纠错收益尚未获确认，不能说 Auditor 普遍无效。预测没有统一赢家，T5 有效 n 不足，最终 25 个模型均为 Linear；语义复核仅 9/30 有效，无法可靠估算科研检出率。消融比较完整审计策略的处理效应，不是完全隔离的推理能力。

## 交付边界

课程第三章四项必做与角色消融进阶挑战均有对应交付证据，可以提交导师审阅；信息生命周期调查补充了系统架构和证据流说明。
课程交付完成不等于 OpenCollab 上游接受补丁；Issue 等待维护者反馈，生产补丁尚未达到完整上游合并标准。
本次只更新文档和入口，不修改生产代码、冻结配置、原始证据或账本，不读取凭据、不重跑实验、不调用模型、不开展 A/B/C 对照，也不创建 Issue/PR。完成即停止。
