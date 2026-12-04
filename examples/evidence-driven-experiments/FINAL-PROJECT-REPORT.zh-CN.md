# 第三章最终项目报告：Evidence-Driven Multi-Agent Experiment System

归档日期：2026-12-04（北京时间）。这是第三章交付索引与验收说明，不是新一轮实验。

## 1. 总体验收与尚缺事项

项目已实现、完成五任务真实模型对照，并形成真实框架问题、生产补丁与定点验证证据。
后续信息生命周期调查与独立 Auditor 角色消融现一并纳入交付；本次仅整合文档，不新增实验或模型用量。
**第三章四项要求的交付证据现已齐备，可交导师审阅和演示。C1 已正式提交为 [上游 Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)。**
提交时间为 2026-12-04 09:29:25（北京时间）。提交后回读评论数为 0，尚无维护者回复，等待反馈；不将提交视为上游认可。
反馈状态以该发布回读归档为准，本次文档整合未重新查询上游。
生产补丁已验证指定缺陷场景；上游完整回归/合并门槛仍未达到，课程不要求 PR 必须合并。

| 老师要求 | 本项目证据 | 状态 |
|---|---|---|
| 自主设计并完成项目 | [代码与运行说明](README.md)、[中文 README](README.zh-CN.md)、[架构与契约](docs/v02-architecture.md)、真实 Workflow 与运行轨迹 | 已完成；适用范围限受控表格任务 |
| 用对照实验验证设计 | [五任务报告](verification/edma5-evaluation.zh-CN.md)、[30 次原始记录](verification/edma5/final-results/results.csv)、[冻结协议](docs/edma5-experimental-protocol.md) | 已完成；五任务×两组×三次，保留失败 |
| 定位真实问题并提交 Issue | [C1 最终技术报告](verification/final-closure-20261204/c1-final-review.zh-CN.md)、[正式 Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)、最小复现与去重 | 已提交，等待维护者反馈；提交后回读评论数为 0 |
| 实现改进并验证效果 | [生产代码 c2be6131](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9)、[差异](verification/final-closure-20261204/production.patch)、Before/After、专项测试 | 改进及定点验证已完成；完整绿色回归与 PR 合并验收未完成 |
| 进阶挑战：角色消融 | [Full / No-Audit 报告](verification/auditor-ablation-20261204/report.zh-CN.md)、[另 30 次新运行](verification/auditor-ablation-20261204/analysis/results.csv) | 已完成独立对照与归档；科研正确性真值及语义复核覆盖仍不充分 |

不能用 PR 草稿替代课程要求的 Issue，也不能把未发布草稿当作维护者反馈。

## 2. 自主设计：问题、输入输出与协作

研究问题：在相同工具、数据和总资源限制下，持续单角色与多个独立角色怎样影响表格数据实验的完成、质量、可靠性与成本？
实际应用目标是让系统管理连续科学实验并留下可追溯证据，而非只展示一次 Agent 对话。

输入包括训练 CSV、目标列、分类/回归类型、任务描述、指标、资源限制，以及可选测试 CSV、原始 ID、提交模板、分组或时间字段。
输出包括 Data Profile、带来源假设的 Experiment Card、候选代码与配置、验证指标、预测/模型、审计、失败和修复记录、决策历史及最终报告。
用户要求外部预测时，内部实验成功、外部预测成功与完整应用成功分别判断；不以 Agent 自称成功为准。

核心流程：数据检查与 EDA → 规划假设和实验卡 → 受控执行 → 确定性验证 → 证据审计 → 分析及有限恢复 → 更新记忆 → 下一轮 → 冻结方案 → 独立 Holdout → 可选外部交付。

| 组件 | 实际职责与可信边界 |
|---|---|
| Planner | 从摘要、合法统计和历史提出假设、对照与实验卡 |
| Executor | 选择标准模板或提供受控代码，诊断契约/执行问题并定向修复 |
| Independent Auditor | 在独立上下文读取实际证据，判定 PASS/REJECT/INSUFFICIENT_EVIDENCE；不读取 Executor 完整推理 |
| Python Controller / Validator | 确定性调度、预算、数据划分、产物和指标复核；不是第四个 LLM Agent，Executor 不能修改它 |
| Repository / Memory | 保存完整原始产物，向后续阶段提供紧凑结构化历史及证据引用 |
| Docker Runner | 输入只读、输出隔离、无网络、资源和超时限制、无模型凭据；不是宿主任意 Shell |

OpenCollab 原生 Session、Python Workflow、Tools、Trace 和预算用于执行组织；应用层补充科学数据契约、受限训练与验证、记忆、费用估算和实验状态。
第一版没有采用 Team/YAML。三种职责不等于整次运行只有三个 Session：EDMA-5 Multi 按阶段新建角色会话；原始 30 次中 Multi 共 135 个，Single 共 15 个。

采用多智能体的动机是减少上下文混杂、让实现和审查获得不同信息与职责；其价值需要对照验证，不能由架构图直接推出。
Single-Compressed 是充分优化的持续单角色、持续 Session 基线，同样具备模板、可信工具、外部记忆、证据修复及原生上下文整理。
开放判断由 LLM 完成，指标重算、划分、调度和资源边界由 Python 完成。两组共享的保障不能被归功于独立 Auditor。

应用支持有限分类/回归指标、CPU 模型库和受控特征操作，不是任意数据、任意代码或无限 AutoML 平台。
完整安装、命令和接口以 [README](README.md)、[V0.2 架构](docs/v02-architecture.md)、[基准运行说明](docs/edma5-usage.md) 为准。
真实 API 运行需要独立授权和有效资源，本次文档收尾不需要也没有调用它。

### 信息生命周期与信息管理机制

角色交接由 Python Controller 中介，不是各 Agent 共享完整聊天。Planner 提交结构化 Experiment Card，Controller 校验后重新构造 Executor 输入；Auditor 在新的独立 Session 中接收卡片、代码、验证结果与允许的证据引用，不读取 Executor 的完整对话或自评。独立 Session 首先隔离消息历史和执行状态，不等于独立 OS 沙箱。

Repository 保存 Artifact，Registry 记录其精确 ID、路径、字节数和哈希并在读取时验证；Memory Snapshot 从可信实验状态确定性提取目标、约束、历史、最佳方案、失败与资源摘要。下一轮得到新组装的结构化记忆及按需可读的证据，不自动继承其他角色的全量历史。

Auditor 的 **Exact-ID Evidence Retrieval** 使用 `read_evidence(artifact_id)`：按作用域和文件类型限制读取精确 ID 对应的文本，检查身份并记录已读 ID。它不是任意路径访问或语义检索。引用合法、读过文件与“内容支持结论”是不同层次，后者没有完备的确定性证明。

EDMA 的画像字段投影、Top-N 筛选、历史截取、结构化记忆与精确 ID 读取均为应用层确定性信息管理；OpenCollab 原生 Context Shaping 则整理单个 Session 的模型请求视图，包括工具结果限额、历史裁剪及必要时的 AutoCompact。原始持久化历史与请求视图不能混同；只有真实触发的模型摘要调用才产生相应摘要用量，压缩事件次数不等于模型调用次数。调查样本的 Multi 没有真实摘要调用，补充 Single 样本有一次，不能将原生单会话摘要说成已实现的跨角色生成式摘要协议。

现有能力包括结构化外部记忆、可验证产物和精确 ID 按需读取。语义检索、证据分块/分页、统一全文/摘要交接策略、科学事实摘要的自动核验及完整崩溃恢复尚未实现；A/B/C 信息策略仅做可实现性讨论，没有开展新对照或验证优劣。

入口：[完整调查报告](verification/information-lifecycle-20261204/report.zh-CN.md)、[信息流图源](verification/information-lifecycle-20261204/information-flow.mmd)、[源码证据索引](verification/information-lifecycle-20261204/source-index.json)、[真实轨迹摘录与计数](verification/information-lifecycle-20261204/trace-facts.json)。调查使用历史样本及明确源码基线，不把后来新增的角色预算配置倒推为历史运行配置。

## 3. 对照实验：冻结、五任务与原始结果

历史实验框架固定为 `0d041faca476124d27f9e1d8ce9090decbfc166b`。C1 补丁后来加入项目分支，**不属于 EDMA-5 实验版本**。
每条原始运行保留实际应用源码身份；初始冻结与两次必要适配的版本记录见原报告，不把全部运行重新标成一个后来版本。
模型为智谱 GLM-4.6V、官方 Chat Completions、temperature=0、关闭思考。两组各 15 次新上下文运行，数据划分及训练 seed=42。
每次最多 3 个实验机会，200K Tokens/run、32K/stage、900 秒/run、120 秒/执行、1 CPU、2GB；镜像、模型库、工具与 Validator 相同。
运行交错配对，不共享其他运行的 Holdout 或实验记忆。组织角色、Session 结构、权限与上下文管理是整体方案差异。

| 任务及选择理由 | 实际规模 | 冻结验证协议与主要约束 |
|---|---:|---|
| T1 蓝莓产量：常规连续实验与假设生成 | 15,289 | MAE；随机 9,173/3,058/3,058 |
| T2 马匹健康：缺失、类别与小样本 | 1,235 | Accuracy；241 行分组 Holdout，994 行开发集分层分组三折；冻结前因重复 hospital_number 调整 |
| T3 机器故障：不平衡与指标理解 | 抽样 30,000 | ROC AUC；分层 18,000/6,000/6,000；排除故障结果字段，正例 284/94/94 |
| T4 帕金森：未见受试者泛化 | 5,875，42 人 | MAE；行数 3,396/1,244/1,235，人数 24/9/9；subject 隔离，排除同期 motor_UPDRS |
| T5 单车需求：时间分布变化 | 10,886 | MAE；按时间 6,531/2,177/2,178；排除 casual/registered，统一日历特征 |

T2 不断言合成 hospital_number 一定对应真实同一匹马。T5 使用给定天气，不是未知未来天气的长期预测，也不是 Kaggle 原 RMSLE 排名复现。
每任务有不调用 LLM 的 Dummy/Linear 参考，[预检与哈希](verification/edma5/data-preflight.json)、[参考模型](verification/edma5/references.json) 均保留。
五个任务不直接混合求预测指标算术平均。

### 原始正式评测（Analysis A，不能被补偿覆盖）

30 次全部结束，27 次交付，73 个有效实验；27/27 个有效最终方案通过独立训练指标复现。
三次 Provider 连接故障仍计入端到端失败率、耗时与 Token 成本。完整三实验搜索仅 21/30，不等同于交付率。

| 指标 | Single | Multi |
|---|---:|---:|
| 交付成功 | 14/15 | 13/15 |
| 有效实验 / 预定机会 | 37/45 | 36/45 |
| 验收 / 实际纳入实验 | 37/39 | 36/38 |
| 完成三个实验机会 | 11/15 | 10/15 |
| 记账 Token（含未知预留） | 1,669,469 | 996,342 |
| 运行耗时总和（秒） | 2,785.33 | 2,194.97 |
| Token / 有效实验 | 45,120.78 | 27,676.17 |

| Holdout：均值 ± 样本 SD（有效 n） | Single | Multi |
|---|---:|---:|
| T1 MAE ↓ | 355.0796 ± 4.5240 (3) | 366.1527 ± 8.7911 (3) |
| T2 Accuracy ↑ | 0.6459 ± 0.0024 (3) | 0.6196 ± 0.0346 (3) |
| T3 AUC ↑ | 0.8950 ± 0.0435 (3) | 0.8824 ± 0.0348 (3) |
| T4 MAE ↓ | 7.8757 ± 0.1248 (3) | 7.9237 ± 0.1218 (2) |
| T5 MAE ↓ | 116.8437 ± 36.6423 (2) | 141.9580 ± 1.4781 (2) |

缺失分数没有填零。原始成功预测均值偏向 Single；13 个双方成功配对为 Single 9 胜、Multi 3 胜、1 平。
Multi 原始记账 Token 少 40.32%，耗时少 21.20%，是本任务集中的描述性权衡，不证明全面优越性。
T4 成功重复覆盖不同，不能把可用样本均值解释成稳定胜负。误差、失败、角色与上下文分析见原始报告及独立 JSON/CSV。

### 事后补偿与全部运维成本（Analysis B/C）

原始 30 次不变。另保留三次零请求启动失败和三次批准纠正后的实际补偿，**共 36 条独立记录**，不是改写原来的 30 次。
三个实际补偿全部交付且 3/3 训练复现通过。调整 B 使用原始 27 次成功和三个实际补偿：30/30 条件交付、81 个有效实验。
两组分别为 40/45 和 41/45 个有效实验，均 12/15 完成完整搜索；Token 为 1,776,825 与 1,066,491。
调整后 Single 四任务均值更好，T4 微小反向：Single 7.8757 ± 0.1248，Multi 7.8596 ± 0.1405。
15 配对为 10/4/1，Multi Token 少 39.98%；不能将事后交付率代替原始可靠性。

全部 36 条运维记录 C 保留失败成本：Single 1,790,087、Multi 1,120,055 Tokens，交付 15/17 与 15/19；
82 个有效实验含原始失败运行已验收的部分实验。当时 EDMA-5 研究累计记账 3,028,005（含 33,880 未知预留）；后续消融另行记账，见下节，不混入原实验统计。
标价估算不等于现金账单。三个视图的准确分母、案例及原始表见 [补偿报告](verification/edma5-infrastructure-replacement.zh-CN.md)。

### 科研结论与局限

实验证据支持组织方案存在预测质量、上下文成本与可靠性的权衡，不支持“Multi 一定更好”。
语义核查发现自审文字与真实数值不一致，即使引用 ID 合法、覆盖率为 1，也不保证证据支持结论。
可信 Controller 仍按实测指标选择；审计 PASS 不等于全部科学解释正确。见补偿报告的具体反例。
五任务、每组三次仍是小样本；固定划分不支持跨划分稳定性，模型别名不固定服务端权重，旧比赛可能有预训练污染。
上下文压缩、角色和权限同时变化，历史主实验不能隔离单个机制，也没有单独证明 Auditor 的增量价值；后续角色消融作为独立补充报告如下。
确定性训练复现不是重新运行随机 LLM 全流程；人工注入的审计测试也不是自然出现的框架 Bug。

### 补充实验：独立 Auditor 角色消融

**动机。** 原有 Single / Multi 主对照同时涉及角色分工、Session 结构、上下文管理和权限等因素，无法单独解释 Auditor 的增量价值。因此另做 Full 与 No-Audit 对照，而不是将历史 Multi 与新 No-Audit 混合。

**设计。** 使用五个原 EDMA-5 任务，每任务每组独立运行三次，共 **30 次新运行**。固定 GLM-4.6V、原数据与划分、seed、执行环境、Runner、工具及共同 Validator，采用预定交错顺序和全新上下文。每次总上限 100K Tokens，研究角色共用 60K、审计角色 40K，额度不可相互转移；No-Audit 不把闲置审计额度借给 Executor。No-Audit 仅移除独立 LLM Auditor，由 Controller 按确定性验收继续控制，保留 Validator，不新增 Executor 自审或隐藏替代审计。

历史 EDMA-5 为 200K/run、共享预算，本次为 100K/run 和隔离角色额度，**两套协议不能直接合并统计**。本次两组均重新运行，历史对照、基础设施补偿及账本完整保留。

| 指标 | Full | No-Audit |
|---|---:|---:|
| 正式运行 | 15 | 15 |
| 成功交付 | 12/15 | 13/15 |
| 原生有效实验 / 预定机会 | 26/45 | 41/45 |
| 共享 Validator 通过机会 | 33/45 | 41/45 |
| 记账 Token（含未知预留） | 844,523 | 339,058 |
| 模型调用次数 | 189 | 86 |
| 成功方案独立训练复现 | 12/12 | 13/13 |

No-Audit 记账 Token 减少 **59.85%**，5 次未交付均保留且未重跑。原生有效实验的验收条件存在差异：Full 包含 LLM 审计，No-Audit 为确定性接受，不能把该指标直接作为两组科研正确性的共同真值。共享 Validator 通过机会按“一个实验至少一次确定性通过”计数，分母每组 45；这个辅助口径在分析阶段明确，不冒充预注册主指标。

**关键发现。** 本轮没有观察到 Auditor 提出、经证据确认并成功修复的实质科研问题。Auditor 直接消耗 **470,099 Tokens、98 次请求**。41 条落盘审计中，26 条为有效 PASS，15 条为缺失有效 assessment 后的程序化降级，不是真实错误检出，也不能直接算作科研误报。存在 **9 次相同代码、实验卡和 Runner 输入哈希的重复训练**，见[重训取证](verification/auditor-ablation-20261204/analysis/retraining-forensics.json)。

| 案例 | 已核查事实 | 影响与边界 |
|---|---|---|
| S1：T4-r2-full/e003 | `missing(age)` 被解释成 age≥71，Auditor 认可；实际 age 无缺失，新增列恒零 | 假设与操作语义不一致；该实验未被选为最终方案，不是框架泄漏 Bug |
| S2：T5-r3-full/e003 | MAE 从父实验 139.6012 升至 142.3816，却被 Auditor 称为改善 | 指标方向错述；最终仍选 e002，未观察到改变最终选择 |
| S3：T3-r3-full/e001 | 审计文字将 validation AUC 叫作 Holdout 结果 | 分区错述，不证明实际访问了 Holdout |
| S4：T1-r1-no-audit/e003 | 给无缺失的 honeybee 添加 missing 指示，新增列恒零 | 无信息量的特征尝试；负假设结果不自动等于科研无效 |

案例依据：[S1–S4 事实、产物 ID 与边界](verification/auditor-ablation-20261204/analysis/case-forensics.json)、[可执行核查代码](benchmarks/auditor_ablation_case_checks.py)。它们不是完整缺陷库存，S2/S3 的审计文字仅在 Full 存在，不能按案例数量直接计算两组缺陷率；事后核查有完整 Worker 源码和统计，也不冒充同等证据下的模型能力比赛。

**结论与局限。** 在当前实现、模型、任务和可信验证边界下，独立 Auditor 带来了明确的资源与恢复成本，但尚未展示可确认的科研纠错收益；不能据此宣称 Auditor 普遍无效。

- 五任务、每组三次仍是小样本；预测没有统一赢家：有效任务级均值中 No-Audit 在 T1–T3 较好，Full 在 T4–T5 较好，不混合平均不同量纲指标。
- T5 有效预测只有 Full 2 个、No-Audit 1 个，缺失不能填零；保留失败成本，避免将有效分数均值当成无条件性能结论。
- 最终选中 25 个模型均为 Linear；共享 Validator 已强制执行关键划分与实验约束，不能将这些共同保障归功于 Auditor。
- 事后盲化语义复核仅 **9/30** 个有效提交（Full 6、No-Audit 3），其余受预算准入或输出截断影响；不能计算可靠的科研检出率、误报率或 Defect Escape Rate。同一模型赞同也不是科学真值。
- 本实验估计完整审计策略及其反馈、调用、时间和调度成本的作用，不是完全隔离的 Auditor 推理能力。参与者可从任务字段看到策略，不能声称完全盲化。

新增记账为 **1,267,738 Tokens**（含 42,944 未知预留），包含 Smoke 42,421、正式运行 1,183,581 和事后复核 41,736；沿用历史账本后为 4,295,743。预留不是实测用量，标价估算不等于现金账单。本次文档整合没有新增调用或用量。

完整入口：[中文报告](verification/auditor-ablation-20261204/report.zh-CN.md) / [英文报告](verification/auditor-ablation-20261204/report.md)、[30 次原始结果](verification/auditor-ablation-20261204/analysis/results.csv)、[实验协议](docs/auditor-ablation-protocol.md)、[冻结配置](verification/auditor-ablation-20261204/manifests/protocol-frozen.json)、[证据与代码索引](verification/auditor-ablation-20261204/README.md)、[复现命令](verification/auditor-ablation-20261204/commands.md)、[测试结果及范围](verification/auditor-ablation-20261204/test-report.md)。

## 4. 定位真实框架问题：C1

C1：有界清理取消正在进行的原生模型关闭后，资源关闭可能失去可靠继续路径。
Session 的引用释放/错误缓存、LLMClient 的 close-start 标志与 SDK 自身状态导致重试不能恢复原 transport.aclose。
正常取消传播不是问题本身；不能简单重置引用标记，否则有重复释放风险。加 Lock 也不保护被取消的 await。

最终 main、PR281 版本、正常对照、Session deadline/caller cancel、直接客户端 cancel 和实际 TCP 资源状态均在
[最终 C1 报告](verification/final-closure-20261204/c1-final-review.zh-CN.md) 中定点核实。
探针不需要 API Key、外部网络或数据，用真实框架 Session/LLMClient、SDK/httpx 与 Event 控制时序，不是 Mock 一个内部函数返回错误。
框架 helper 返回 False 是正确报告未清理，不能描述成虚报成功；原失败状态与最终手动释放过程均留档。

问题与项目生命周期需求相关，但不把 EDMA 的三次连接故障、未知用量或模型质量归因于 C1，也不声称安全漏洞或普遍泄漏。
经用户明确授权，最后一次上游去重未发现新同类 Issue，已按官方 Bug Report 字段提交 [Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)。
回读正文与批准稿逐字一致，原复现、版本、证据与适用边界均保留。提交回执和查询见 [发布记录](verification/final-closure-20261204/issue-publication.md)。
尚无维护者回复，等待反馈；没有把待反馈状态写成认可或修复完成。

## 5. 改进实现与验证

独立生产分支：[fix/c1-owned-model-close](https://github.com/wangzgui/OpenCollab/tree/fix/c1-owned-model-close)。
最终生产提交：[c2be6131](https://github.com/wangzgui/OpenCollab/commit/c2be613124529c093b9693e1b63e53c387c8a3a9)。
只改相关核心生命周期、测试和中英文文档，共 10 文件，不进行 EDMA V0.3 优化。

方案保留独立的关闭所有者 Task，等待者取消仍正常传播而不取消资源关闭；共享模型引用只释放一次。
重复/并发等待复用同一操作，底层异常保持身份；原生自动支持，自定义 Provider 显式选择，旧取消契约保留。
SDK 与 Workflow 能观察 pending，而不把仍持有资源的关闭任务当成普通执行 Task 中断。

相同七种场景、每种每版本三次的 Before/After 保留失败与正常对照，生产版完成资源释放；指定相关回归 122 项通过。
此前 C1 收尾仅复核同一组场景，不重跑全量套件，没有发现触发一次小范围修正的明确 C1 回归。
之前初版兼容性回归、测试构造错误、PATH 配置错误及中断结果保留，未降低断言或删除失败。
实际资源关闭、取消语义、幂等、共享引用、异常和并发结果详见新旧报告与原始 JUnit。

代价：原生 client 多一个 close owner Task，Session 路径共多两个；已有微基准记录了延迟和分配峰值，不宣称零开销。
永久挂起的 transport 仍需活着的事件循环及上层策略；无通用强制关闭保证。尚未完成平台/Python 矩阵和 PR281 补丁移植。
**过去完整回归未绿，仍有未排清差异与超时；专项通过不满足上游要求的完整绿色合并门槛。** PR 草稿与 Issue 草稿分别保留，不自动发布。

## 6. 交付与讲解路径

1. 从 [中文 README](README.zh-CN.md) 解释输入输出、角色、可信边界与端到端命令，再看一条已留档 Workflow；不需要现场消耗 API。
2. 展示 [原始 30 行结果](verification/edma5/final-results/results.csv) 与失败，再看任务级均值、SD 和有效 n；随后单独解释补偿视图。
3. 用 [独立最小复现](verification/c1-review-20261203/README.md) 说明 C1，展示正常与取消对照、源代码和 Socket 观察。
4. 对照 [生产补丁](verification/final-closure-20261204/production.patch)、专项测试和开销，展示 [正式 Issue](https://github.com/RISE-X-Lab/OpenCollab/issues/285)，明确等待反馈与完整回归的合并门槛。
5. 用[信息生命周期调查](verification/information-lifecycle-20261204/report.zh-CN.md)及图源解释信息怎样流动、保存和按需读取，再展示独立的 [Auditor 消融](verification/auditor-ablation-20261204/report.zh-CN.md)，说明已确认事实与尚不能回答的问题。

不提交原始比赛数据、私人凭据、Holdout 标签或序列化模型；公开证据索引与私有数据哈希用于关联复现。
保留此前所有提交和实验原始文件。早期 C1 收尾归档位于 `verification/final-closure-20261204/`；信息调查与角色消融分别位于 `verification/information-lifecycle-20261204/` 和 `verification/auditor-ablation-20261204/`，本次仅将其整合进最终报告和导航。
课程四项必做及角色消融进阶挑战均有对应证据，可按 [DELIVERY.md](DELIVERY.md) 提交导师审阅。后续维护者反馈按实际发生记录；若另行寻求合并 PR，还须单独完成标准环境回归。
本次没有修改生产代码、冻结配置、原始证据或账本，没有重跑实验、执行全量测试、调用模型、读取凭据，也没有创建 Issue/PR 或开展 A/B/C 信息策略对照。课程交付完成不等于上游认可或生产补丁已可合并。
