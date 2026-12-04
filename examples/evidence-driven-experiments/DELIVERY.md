# 第三章最终交付导航

项目：**Evidence-Driven Multi-Agent Experiment System（EDMA）**。
本页按董老师的四项要求导航；详细结果以链接中的原始报告和记录为准。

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
- [正式真实运行轨迹与证据索引](verification/live-edma5-formal/index.json)
- [失败分析](verification/edma5-failure-analysis.md)，包含真实失败而非仅成功 Demo。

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

## 交付边界

课程第三章四项要求均已有对应交付证据，可以提交导师审阅。
课程交付完成不等于 OpenCollab 上游接受补丁；Issue 等待维护者反馈，生产补丁尚未达到完整上游合并标准。
本轮完成即停止，不新增 EDMA 功能、模型实验或下一轮研究。
