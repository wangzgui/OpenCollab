# EDMA 第三阶段：OpenCollab 框架问题调查

调查日期：2026-12-03。EDMA 开发基线：875a67e72da85abe2071382c027ad10bcf2a8ea3。OpenCollab：0.9.6，固定提交 0d041faca476124d27f9e1d8ce9090decbfc166b。检查时上游 main 与固定版本相同，不能把它们算作两套独立验证。[English report](framework-investigation.md)。

## 1. 最终选题与证据边界

本轮选定一个**公开 API 的组合能力局限，适合提交 enhancement**：

> 让原生 Schema 捕获和纠正流程，也能够使用逐次执行结果与 RunControl。

不是把文档允许的 None 返回认定为实现 Bug，也不是声称框架丢失了全部诊断信息。源码和反例均证明，公开 Session 检查、异常记录、快照与 journal、清理等待和 Trace 已经能提供相当多的信息。

真正的缺口更窄：ctx.agent(schema=...) 有原生结构化捕获与纠正，但没有对应的丰富执行结果和 RunControl 参数；ctx.agent_run() 有后两者，却没有原生 schema 参数。应用想同时使用两套能力，需要自行关联 Session，或者自行实现结构化捕获及纠正策略。

本轮没有修改框架核心、EDMA 冻结科学配置、历史实验结果，也没有调用真实模型、重新执行五任务或提交上游 Issue、评论、PR。交付的是可复核的调查材料与待审阅草稿：

- [完整证据目录及命令](framework-investigation/README.md)。
- [英文正式 Issue 草稿](framework-investigation/issue-draft.md)及[中文解释](framework-investigation/issue-draft.zh-CN.md)。
- [候选问题清单](framework-investigation/candidate-issues.md)、[源码分析](framework-investigation/source-analysis.md)、[上游排重](framework-investigation/upstream-search.md)。

## 2. 历史回顾与候选筛选

审查范围包括初始 MVP、V0.1 Smoke/Pilot、V0.2 契约与上下文优化、GLM-4.6V 兼容性、正式 30 次运行及故障补偿。共登记 17 项现象，来源与缓解措施见候选清单；[分阶段证据索引](framework-investigation/historical-stage-index.json)链接原始记录。对四个审计与重训案例逐次读取了原始 Session。

| 候选 | 真实性及框架关联 | 影响与通用性 | 独立复现 | 既有机制、重复性及风险 | 结论 |
|---|---|---|---|---|---|
| 原生 Schema 与执行控制组合缺口 | EDMA 实际存在两种接口混用，签名直接验证 | 影响结构化工作流的自动恢复集成，不限于 EDMA | 17 个 SDK 场景，含可工作的替代方案 | PR202/236 已提供相关能力，PR281 正在推进其他恢复修复；需谨慎处理预算和取消 | 选为 enhancement |
| 缺失审计进入代码修复 | 原始重复输入、调用轨迹和 Controller 分支一致 | 造成不必要重训 | 四案例取证中区分三例与一例语义误报 | 根因包含 EDMA 自身分流错误 | 单独记录，不包装为框架命令 |
| 压缩导致重要约束丢失 | 有压缩与重复信息成本，尚无丢失关键约束的具体证明 | 组织方式的 Token 差异受到多种因素影响 | 未获得独立单因素失败复现 | 已有阈值、固定上下文和 RunControl 控制 | 不报告压缩 Bug |
| 自定义工具被误判循环 | 存在真实循环终止，但重复操作本身无效 | 尚无有效调用被阻断的证据 | 未证明误判 | ToolFacts 等已有扩展，削弱保护存在风险 | 否定当前指控 |
| Token 未耗尽即停止 | 输入预留超过余额，源码与历史一致 | 正常资源授权保护 | 预算边界路径可复现 | 不能把剩余总额度等同于下一次请求可负担 | 不认定 Bug |
| Provider、启动器及历史上游测试失败 | 现象真实，归属不同 | 网络异常、应用启动适配、环境依赖与偶发现象 | 保留原失败；历史测试独立重跑通过 | 缺少稳定核心缺陷证据 | 排除出主选题 |

V0.1 中文件名当代码、字典与属性混淆、不允许的导入，归为模型/应用契约问题。V0.2 曾向模型声明可读、实际上拒绝 task/profile，属于应用权限实现错误。首次补偿的三个零调用启动失败也是我们新增预算适配器的错误，不是 OpenCollab 缺陷。

## 3. 调用链与现有公开机制

[源码定位表](framework-investigation/source-map.json)保存了 20 个模块的精确定义范围、文件摘要和不可变上游链接。关键入口如下，行号对应固定提交：

| 文件与位置 | 作用 |
|---|---|
| opencollab/application/workflow.py:520 | WorkflowContext.agent，预算租约、并发许可、Schema 分派、清理所有权 |
| opencollab/application/workflow_structured.py:70 / 176 | 首次结构化执行与强制纠正 |
| opencollab/application/structured_output.py | Schema 校验、捕获、触发取消 |
| opencollab/application/workflow_agent_run.py:18 / 55 | WorkflowAgentResult 与 agent_run |
| opencollab/application/workflow_budget.py:150 | 实际可用 Session 预算上限 |
| opencollab/application/run_control.py:23 / 36 / 51 | BudgetSnapshot、BudgetDecision、RunControl |
| opencollab/bootstrap/_workflow_runtime_session.py | 实际 Session 构建及运行时接线 |

完整过程是：agent 获取共享预算租约与并发许可 → 创建 StructuredOutputTool → 创建探索 Session → 执行工具及 Schema 校验 → 有合法捕获则返回字典 → 无捕获时可能创建只允许捕获工具的纠正 Session → 共享原租约及剩余期限 → 返回捕获或 None。

需要保留以下区别：

- 普通文本完成不等于结构化提交成功，父 Workflow completed 也不保证每个子调用都成功。
- 无合法提交、部分预算停止、超时、上下文溢出路径可以得到 None，同时没有异常记录。
- agent_failures 用于异常，不是所有正常停止的全集。
- 无效 Schema 定义可在 Session 创建前抛出 ValueError；调用方取消会传播；预算获取也可能在创建前抛出 WorkflowBudgetExceeded。因此“所有失败都吞掉并返回 None”同样不成立。
- 纠正沿用原预算和剩余时间，不会凭空增加额度。
- 合法结构化捕获通过取消事件结束执行，原始 Session 终止原因可能是 interrupted by user。未来的逻辑结果必须识别捕获成功，不能仅按底层停止状态判断失败。
- 超时后的清理由公开 pending_cleanup_tasks 和 wait_for_pending_cleanup() 持有；本轮复现等待后全部排空，未证明泄漏。

现有可用替代机制均已纳入调查：ctx.sessions、ctx.agent_failures、最终 RunResult、公开快照读取器、Trace、清理等待。读取历史状态必须同时回放 journal，不能只打开初始 JSON。顺序调用时，比较调用前后的公开 Session 集合可以重建若干状态。

另一个可工作的方案是向 agent_run 提供不同名称的自定义 Schema 工具。本轮已验证；代价是应用自己负责捕获与纠正策略。直接搬用名为 structured_output 的内部工具会因保留名称被拒绝。

这些反例使最终选题从“不可观测”收窄为“原生能力不能直接组合”，而不是否认已有公开接口。

## 4. 三次缺失审计的真实过程

重点案例是 T3-r2-multi/e001、T2-r2-multi/e001、T5-r3-multi/e001。[历史索引](framework-investigation/historical-evidence-index.json)和[逐例取证](framework-investigation/raw-results/historical-final)保留了窗口内工具错误、模型调用、终态、验证与每折运行比较。

三例最初均向 structured_output 提交了不允许的 required_pass_citations 字段，Schema 正确报错。模型继续读取证据后，下一请求的输入预留已超过剩余额度。

| 案例 | 探索：输入预留 / 剩余 Token | 纠正：输入预留 / 剩余 Token | 首轮审计调用数 / 实测 Token |
|---|---|---|---|
| T3-r2-multi/e001 | 9,768 / 7,378 | 13,911 / 7,378 | 5 / 24,622 |
| T2-r2-multi/e001 | 10,398 / 10,266 | 15,019 / 10,266 | 4 / 21,734 |
| T5-r3-multi/e001 | 9,776 / 8,325 | 13,823 / 8,325 | 5 / 23,675 |

框架的原生纠正确实启动了新 Session，但三个纠正 Session 的模型调用数均为 **0**。因此不能说模型在第二轮纠正又输出错了：第二轮请求根本未获准发出。

三个窗口中均无被接受的结构化捕获。历史 Python 返回值当时没有直接打点；None 是结合捕获缺失、Session 终态和固定源码返回分支推得，证据中明确标为“源码推导”，不冒充直接日志。

随后 Controller.audit 的证据修复分支要求 payload 是字典。None 不满足该条件，进入代码修复，清除 last_validation 并重复训练。这是 EDMA 的恢复策略问题。框架并没有要求重新训练。

三个相同实验尝试共重复 **5 个训练作业**，因为 T2 的一次尝试包含三折 CV。对应每折输入完全相同，前后确定性验收均通过且指标相同。额外 Executor 为 **3 次调用、8,392 Tokens**；重复 Runner 耗时合计 **37.9995 秒**，其中 pipeline.fit 仅 **0.3263 秒**。

这些数字是已观察到的下游成本，**不是新 API 已经实现的节省**。完整归因是“无效模型提交 + 正常预算保护 + EDMA 分流错误 + 接口组合不便”，不能单独归罪于框架。三次首次失败审计合计 70,031 Tokens，也不能全部算作可避免浪费。

T5-r2-multi/e002 另有一次重训：它已捕获合法 REJECT，Auditor 却误以为可信转换生成的平方特征缺少 PolynomialFeatures。这属于语义误报，不属于上述三次缺失结果；也不应期待更丰富的执行结果自动修复科学判断。

## 5. P1、P2 与否定性结论

V0.1 Single 使用 106,185 / 120,000 Tokens，余额 13,815 小于下一请求所需输入 20,088。该停止是正确的预算保护；后续通过公共 RunControl、外部结构化记忆与生命周期预留改善应用使用方式，不能宣称修复了框架 Bug。

补偿调整后的 Single/Multi 为 15/142 个 Session、370/45 次上下文检查、328/0 次长度变化事件。Multi 在有效配对中的 Token 优势来自完整组织方式对照，不能据此认定压缩机制有缺陷。源码已有估计校准、协议组保留、固定上下文、阈值控制；本轮没有找到关键任务约束因压缩而丢失的直接证据。

V0.2 使用 BudgetDecision.final_prompt 注入实时 Controller 状态，是公共接口的正常应用。Single 的普通文本进度总结符合 agent_run 的文本完成契约，不能仅凭这一现象推断上下文丢失。

自定义工具方面，ToolFactsCollector、ToolRuntime.observations、_LoopBatch.finish 以及 loop_workspace_observer 已有进展表达能力。不能声称框架只理解文件系统变动。T2-r1-single、T5-r2-single 的已有证据仍以应用证据读取与引用白名单不一致、重复无效操作为主，未证明有效状态依赖调用被误阻断。该方向暂不作为上游问题。

历史上游快照测试曾出现子调用未结束的失败，旧隔离重跑通过；本轮独立重跑又通过 1 项。保留旧失败，但没有稳定复现依据，暂不报告为新缺陷。

## 6. 最小复现与测试结果

[复现脚本](framework-investigation/reproductions/structured_call_probe.py)直接使用真实 OpenCollab SDK，通过注入的确定性离线 Provider 驱动 Session、Schema 校验、纠正、预算准入、取消和清理。没有 Mock 某个内部函数返回 None；不依赖数据集、sklearn 训练、Docker 或真实 API。

共 17 个场景，覆盖正常捕获、纠正成功、无提交、两轮均无有效结果、Schema 错误、超时、溢出、Provider 异常、零调用预算停止、构建错误、取消传播、agent_run 的丰富结果及可工作替代方案。[简表](framework-investigation/probe-summary.json)及[完整原始结果](framework-investigation/raw-results/final-probe-002/results.json)均已归档。

脚本中的 Usage(10,3) 明确为模拟用量，不代表 GLM Token，不进入真实资源账本。父 Workflow 有意接住被测错误以记录观察，因此父流程成功不能被拿来掩盖子调用失败。

从本证据目录执行：

```bash
python reproductions/structured_call_probe.py --output /tmp/opencollab-structured-probe
python -m pytest tests -q
```

可用 --cases 只运行目标场景；输出目录必须新建。所需依赖来自现有固定 OpenCollab 环境；本轮未安装依赖。

| 验证范围 | 实际结果 |
|---|---|
| 新增真实 SDK 调查测试 | 18 通过，零跳过 |
| 相关上游结构化、RunControl、上下文及循环测试 | 212 通过，2 项在准备阶段因缺少 Linux git 失败 |
| 历史快照失败节点的独立复跑 | 1 通过 |
| 新增复现与测试 Python lint | 修正一处过长说明字符串后通过 |

两个 Git 失败不是通过，也不是框架回归；原始 XML 已保留。本轮是针对性调查验证，没有把 V0.2 原有完整回归的历史结果改写为本轮结果。[测试汇总](framework-investigation/test-results.json)。

## 7. 上游排重结果

已读固定版本的 CONTRIBUTING、三种 Issue 表单、相关开发文档和源码，检索 open/closed/merged 的相关 Issue 与 PR。[查询记录](framework-investigation/upstream-search-results.json)保存刷新后的检索结果，[排重说明](framework-investigation/upstream-search.md)记录关系和局限。

已合并的 PR201、202、212、236、159、149 分别涵盖 RunControl、agent_run、预算说明、清理所有权、安全异常链及工具进展，不应重复声称这些能力不存在。

[PR281](https://github.com/RISE-X-Lab/OpenCollab/pull/281)仍在开发，包含其他结构化纠正、预算和恢复修复。检查其 f439c26c4de5f419f063dd06d6c0a30a8f9252eb 版本签名，仍未组合 schema + agent_run 或 schema agent + RunControl。本草稿需要引用它、避免重复其已处理的细节，而非对其实现效果作未测试的评价。

当前可见 Issue 中未找到准确覆盖本组合需求的条目。撤回、删除、私有或未索引讨论不在这个结论覆盖范围内。未向上游发送任何内容。

## 8. 改进建议与下一阶段验证

建议保持旧 agent(schema) 行为，新增 opt-in 的结构化执行结果，或使 agent_run 支持 schema。复用原生捕获和纠正，提供合法 value、稳定逻辑原因、探索/纠正 Session 引用、实际用量与额度、清理状态及脱敏诊断，允许 RunControl 跨两个阶段使用。

预期收益是减少调用方重建状态的工作，使审计级恢复更容易表达。代价是公开类型维护、并发关联和生命周期复杂度。必须保留共享预算、原期限、取消传播、晚到用量和清理所有权，不能给纠正新预算，也不能把复制历史重复计费或将捕获取消当成失败。

第四阶段应先离线做同响应、同预算的接口前后对照，测量恢复分流、额外请求、重复训练和清理/计量正确性。EDMA 的“缺失审计只恢复审计”属于另一个应用策略变更，必须单独测，不能把组合改动的效果全算作框架收益。还需覆盖同名并发、过滤、构建失败、超时、纠正预算不足及晚到 usage。

本阶段尚未实施该改造，也没有前后收益结果；已给出可执行复现与后续验证设计，不用推测替代实测。

## 9. 资源、保存与交付状态

本阶段真实模型请求 **0**，新增付费 Token **0**。研究累计记账仍为 **3,028,005 Tokens**，包括 **33,880 Tokens** 历史未知预留；[账本保护记录](framework-investigation/resource-preservation.json)保存原摘要。

框架及冻结应用源码保持原状，旧正式与补偿运行、Manifest、统计报告和资源记录均不覆盖。新增包仅包括调查代码、脱敏证据、测试、源码定位与报告，不包含原始数据和凭据。

证据对 API 形态、离线执行差异与真实重复工作的支持较强；对未来补丁能节省多少成本、问题跨项目多普遍，尚无实验结论。当前交付可以进入用户审阅；正式上游反馈与第四阶段实现仍待确认。
