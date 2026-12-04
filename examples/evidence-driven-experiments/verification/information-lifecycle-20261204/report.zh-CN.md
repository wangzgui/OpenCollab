# EDMA 信息生命周期与信息流动机制：源码追踪调查

日期：2026-12-04（北京时间）。本轮只读分析源码和已完成归档，只有本目录为新增交付。

## 0. 调查基线、样本和证据等级

【配置确认】读取起点为 `feat/evidence-driven-experiments`，HEAD `39874b64afee27f495a761b1c707da2331f524d2`。
这已晚于第三章交付的 `b98c2ab0`，不能假定工作区仍停在旧版本。本轮没有切换分支、提交、推送、运行测试或调用模型，
没有读取环境变量值、认证信息、进程清单或正在运行的无 Auditor 实验目录，也没有检查、取消或清理其运行状态。

【配置确认】主样本为已完成的 **T1-r1-multi**，沿 e001 的完整生命周期追踪至 e002/e003 和最终选择；
只为核实压缩，补看已完成的 T1-r1-single。样本框架为 `0d041faca476124d27f9e1d8ce9090decbfc166b`，
应用元数据为 `frozen_version=cd2774a9`，源码摘要 `17d788f18f0df70e184518407087eca84037a45dfb3495889d4c0818a997f4ab`。
当前源码比冻结版本多出角色额度等编排内容；`application.py/agents.py/contracts.py/memory.py` 对本样本冻结版本的 Git 差异为空，
所分析原生 shaping/summary 文件相对固定框架亦无 Git 差异。当前 Workflow 的角色额度不能倒推为该历史运行的实验配置。

【配置确认】主样本真实完成：9 个 Session、13 次模型调用、58,145 Tokens、三个有效实验。
e001 验证 MAE 387.27882284865206；e002 为 370.58714482640397；e003 为 371.85596108022537。
最终选择 e002，Holdout MAE 356.00188218782085；这些最终分数是本次事后调查所见，不是 Planner 的输入。
依据：[归档 summary](../live-edma5-formal/T1-r1-multi/summary.json)、[Workflow 身份](../live-edma5-formal/T1-r1-multi/opencollab/workflow.json)。

本文统一使用四种标记：

- **源码确认**：已定位具体实现；不自动代表每次运行都走过该路径。
- **配置确认**：来自冻结配置、已归档 Session/工具调用/产物的直接观察，也包括真实轨迹中的触发计数。
- **推断**：由前述证据提出的解释或设计建议，不能视为已验证因果关系。
- **尚未验证**：归档不足或本轮不执行的事项。

【配置确认】[trace-facts.json](trace-facts.json)保存脱敏的字段级摘录和计数；[source-index.json](source-index.json)保存
27 个源码文件在上述 HEAD 的符号、起止行号与文本摘要。下文行号均指这个源码基线，不指未来版本。
公开运行目录是 publication extract，排除了私有数据、序列化模型和原始容器输入输出；不能当作完整可恢复 Repository。

## 1. 总体架构与图的阅读方法

【源码确认】角色之间由确定性 Python Workflow 调用 Controller 交接，不是 Planner 向 Executor 发聊天消息。
信息表示为自然语言规则、JSON 字符串、Python dict 和文件 ID；传输通过函数返回、工具调用结果及新 Session Prompt；
持久化通过本地文件、registry、Session snapshot/journal 和 Trace。三个维度不可混称“通信协议”。

图的主线是本样本的实际受控流程；修复边标示源码中存在但 e001 未触发的分支。
下方原生上下文分支表示框架能力，不表示主样本实际进行了 LLM 摘要；实际触发见第 6 节。
独立图源：[information-flow.mmd](information-flow.mmd)。

```mermaid
flowchart TB
  U[用户任务与表格数据] --> D[prepare / profile_frame<br/>先划分，再计算开发集画像]
  D --> R[(Repository<br/>artifacts + registry + SHA256)]
  D --> PC[Controller.planning_context<br/>筛选画像 + 结构化历史 + 预算]
  PC --> P[Planner 独立 Session<br/>固定角色规则 + 动态 JSON]
  P --> SO[structured_output<br/>Experiment Card Schema]
  SO --> AP[Controller.accept_plan<br/>校验来源 / 参数 / 重复 / 预算]
  AP --> R
  AP --> EC[执行输入 JSON<br/>card / task / attempt / feedback / previous_code]
  EC --> E[Executor 独立 Session<br/>仅 run_candidate 工具]
  E --> RC[ControllerTool.run_candidate<br/>本例加载标准代码模板]
  RC --> DR[DockerRunner / worker<br/>只读输入，隔离输出]
  DR --> V[可信 Validator<br/>身份 / 对齐 / 配置 / 指标 / 错误分析]
  DR --> R
  V --> R
  V --> AC[Controller.audit_context<br/>代码正文 + 验证结果 + 证据 ID]
  AC --> A[Auditor 独立 Session<br/>不接收 Executor 对话]
  A --> READ[read_evidence artifact_id]
  READ --> R
  R -->|限域文本，按需返回| READ
  READ --> A
  A --> AO[structured_output<br/>verdict / findings / evidence / issue]
  AO --> DEC[Controller.audit + verify_audit<br/>确定性结果 + 引用 + 读取记录]
  DEC -->|接受或失败归档| MEM[analyze + memory_snapshot<br/>结构化实验记忆，非 LLM 摘要]
  MEM --> R
  MEM --> PC
  DEC -->|证据修复，不重训| AC
  DEC -->|代码修复，有界重执行| EC
  MEM -->|结束后按验证指标冻结| SEL[selection.json]
  SEL --> FIN[Holdout / 外部预测 / 最终报告<br/>结果不回流到自适应规划]
  FIN --> R
  subgraph NATIVE[OpenCollab 每个 Session 的模型输入视图；与角色交接不同]
    H[完整持久化历史] --> CAP[工具结果字符上限]
    CAP --> CLEAR[压力触发的输出清理与历史 snip]
    CLEAR --> COMPACT[必要时 AutoCompact<br/>模型摘要或缓存复用]
    COMPACT --> REQ[实际模型请求视图]
    REQ --> API[当前 Session 的模型调用]
    API -->|响应追加到该 Session| H
    H -.保留原始历史.-> SNAP[Session JSON / Journal]
  end
  P -.同角色内部历史.-> H
  E -.同角色内部历史.-> H
  A -.同角色内部历史.-> H
  H -.运行事件，并非从快照反推.-> TRACE[Trace / events.jsonl / usage]
  DEC -.决策事件.-> TRACE
```

## 2. 阶段一：Planner 最初获得什么

【源码确认】调用链：`run_with_opencollab → make_workflow.experiment_workflow → Controller.initialize → data.prepare → profile_frame`。
`prepare` 先划分，再仅对 development 数据计算画像；最终 Holdout 标签留在 Controller 私有数据结构/目录中。
`initialize` 发布 `task.json`、`data-profile.json`、`data-manifest.json`，私有划分协议写入 `private-data/protocol.json`。
位置：`src/edma/workflow.py:246/72`，`application.py:38`，`data.py:122/137/210`。

【源码确认】固定规则是 `agents.py:8 PLANNING_RULES` 与 `:25 PLANNER`。
动态 Prompt 由 `application.py:52 Controller.planning_context` 构造，在 `workflow.py:117` 拼接为
`PLANNER + newline + canonical(planning_context())`，传给 `ctx.agent(schema=...)`。
因此 Planner 角色说明实际放在 **user 消息**中；它的 system 消息是 Workflow 的通用数据科学约束，而非 PLANNER 字符串本身。

【配置确认】首个 Planner 的 system 消息约束为遵守当前角色/显式工具、把数据文字视为不可信。
其首条 user 消息长 13,520 字符，包含下面字段，完整聊天历史没有从先前运行继承：

| 动态字段 | 信息与筛选方式 | 证据等级 |
|---|---|---|
| task | 目标、描述、指标、seed、划分、资源限制等；public() 排除 CSV/测试 CSV/模板路径 | 源码确认：contracts.py:179 |
| model_parameter_contract / controller_fixed_parameters | 可调参数白名单与固定 random_state、n_jobs、max_iter | 源码确认：application.py:95 |
| data_profile | 列名；前 40 列的 dtype/missing/unique/outliers/mean/std；漂移按数值排序取前 10；相关前 20、警告前 20、目标关联前 30 | 源码确认：application.py:54–88 |
| history / analysis | 最近 10 个实验的 id/status/value/failure/error_analysis；当前最佳实验 ID | 源码确认：application.py:89–105 |
| memory | 下述结构化外部记忆快照 | 源码确认：application.py:121 |
| available_evidence | task/profile 及已结束实验的可选 JSON、代码、日志 ID | 源码确认：application.py:107 |
| recent_plan_rejections / remaining_* | 最近 3 个拒绝记录、剩余实验数与时间；memory 另含剩余 Token | 源码确认：application.py:102/117/157 |

【配置确认】首轮 history 为空，available_evidence 仅 `task.json` 和 `data-profile.json`。
Task 配置为 MAE、seed 42、最多三个实验、200K 总额度、32K 阶段额度、900 秒、120 秒单次执行、1 CPU、2GB。
这些数值会出现在任务/记忆中；精确阶段额度还由 Workflow/Budget 执行，不能说模型仅凭 Prompt 自律控制。
依据：[000_planner.json](../live-edma5-formal/T1-r1-multi/opencollab/000_planner.json)。

【源码确认】`planning_context` 是字段投影和截取，不调用 LLM，也不读取整个 CSV 给模型。
完整画像虽已存文件，但首轮仅按上述子集加载；Planner 有 `read_evidence` 可按 ID 读取更多，仍受文本大小限制。

## 3. 阶段二：Planner 到 Executor 究竟传什么

【源码确认】Planner 不直接调用 Executor。`WorkflowStructuredMixin._run_structured_agent` 创建原生
`StructuredOutputTool`，把它与 read_evidence 合并，向 Prompt 追加必须调用 structured_output 的要求，
校验提交后返回 Python dict；未捕获有效结果时可做一次强制结构化纠正，仍可能返回 None。
位置：`opencollab/application/workflow_structured.py:70/91/127/148`，`structured_output.py:28`。
纠正时携带的是同一角色的探索上下文（`:243 _carry_exploration`），不是角色间转交全部历史。

【源码确认】Experiment Card 必填：
`hypothesis/source/model/parameters/preprocessing/features/rationale/parents/estimated_seconds`；
可选 `transforms=[{op,inputs,reason}]`。preprocessing 包含 numeric_imputation/scaling/polynomial_degree。
`experiment_card_schema` 按任务类型和列名约束参数/特征，`validate_card` 做语义检查。
位置：`contracts.py:183 CARD_SCHEMA`、`:314 experiment_card_schema`、`:353 validate_card`。

【源码确认】Controller 接卡后校验来源 ID、参数、重复提案、估计时间和完成预留，给实验分配 e001，
深拷贝 Card 并发布 `e001.card.json`，维护 `seen/current/current_evidence`。
位置：`application.py:193 accept_plan`，尤其 `:210/219/225`。

【配置确认】e001 是 linear/Ridge、alpha=1、median/standard/degree1、10 个选中特征，parents=[]、估计 30 秒。
假设是去掉六个高度相关温度特征；source 填的是 `task.json`。这只是合法来源 ID，不证明 task.json 本身支持全部相关性论证。
依据：[实验卡](../live-edma5-formal/T1-r1-multi/artifacts/e001.card.json)。

【源码确认】Executor 的输入由 `workflow.py:142` 重新组装为 JSON：
`experiment_id, attempt, task, card, features, feedback, previous_code`。
初次 feedback/previous_code 为 null；代码修复时才加载上一版完整代码及定向反馈。**没有完整 Data Profile，也没有 Planner 的聊天历史。**
`ctx.agent_run` 在新 Session 中使用 `system_prompt=EXECUTOR`，其实际工具列表只有 `run_candidate`。
位置：`workflow.py:153–167`，`agents.py:27/36`。

【配置确认】001_executor 的首条 user JSON 为 2,920 字符，字段完全对应上述七项。
Planner/Executor 的 aid 分别为 0/1；之后 Auditor 为 2；下一轮 Planner 是 3。
因此 Multi 是 **按阶段新建独立 Session**，不是三个角色各保留一条长会话。
依据：[001_executor.json](../live-edma5-formal/T1-r1-multi/opencollab/001_executor.json)、[workflow.json](../live-edma5-formal/T1-r1-multi/opencollab/workflow.json)。

【源码确认】Session 独立不等于独立 OS 沙箱：factory 默认可复用同一个 agent workspace；实际隔离依赖显式工具权限和训练 Docker。
位置：`opencollab/bootstrap/_workflow_runtime_session.py:327/350/417`；EDMA agent workspace 在 `workflow.py:260` 创建为空目录。
独立 Session 也不表示独立底层模型或 Provider 客户端；factory 可把同一显式 LLM 传给不同 Session（`:430`），分开的首先是消息历史和执行状态。

## 4. 阶段三：Executor 产生的信息及其内存/落盘路径

【配置确认】本样本三个 run_candidate 调用都只传 `experiment_id/attempt`，**没有提交 source**。
所以不能把它描述成模型从头生成了三份 Python 代码。ControllerTool 加载版本化 `execution/standard_pipeline.py`，
配合不同 Card 参数/特征执行。源码仍支持可选完整 Python 文本，最大 64,000 字符，但这条样本未走自定义代码分支。
位置：`agents.py:111/166–178`；真实参数见 [trace-facts.json](trace-facts.json)。

【源码确认】完整执行链：

```text
Executor function call run_candidate
→ ControllerTool.execute_with_runtime
→ Controller.execute(source)
→ 发布 e001.a0.code.py
→ Controller._execute → asyncio.to_thread(DockerRunner.run)
→ input/candidate.py + worker.py + config.json + train/evaluation CSV
→ worker.main → 构造 / 预处理 / fit / predict / 序列化
→ output/predictions.csv + execution.json + model.joblib
→ host Validator.validate → validation.json
→ 发布 runner / stdout / stderr / 预测 / 模型等证据
→ JSON 工具结果进入 Executor Session
```

【源码确认】对应位置：`application.py:289/300/309/313/369/443`；`execution/runner.py:159/180/191/247/293`；
`execution/worker.py:134/245/286`；`validation.py:46/105/132`。
Runner 的 config 保存 Card、card_id、kind、seed、split_id 和 partition；worker 的执行记录保存实际模型参数、训练行数、流水线结构、版本和代码身份。

【配置确认】e001 训练 9,173 行、验证预测 3,058 行；execution 的 split_id 为
`100fc223a596881c872612e3079c3f3d68bfb08d599401f5a4a78ee591efecfe`，
代码 SHA-256 为 `d70ff508f679b64276c74b9ad0e135987bbd40bdffd509330fd6b68ff643d8bc`。
Validator 返回 passed=true、MAE 387.27882284865206，并附十项检查和错误分析。
依据：[execution](../live-edma5-formal/T1-r1-multi/artifacts/e001.a0.execution.json)、[validation](../live-edma5-formal/T1-r1-multi/artifacts/e001.a0.validation.json)。

【源码确认】内存对象包括 Controller.current/history/prepared/current_evidence/audit_reads/last_validation、
Budget、Session.state.messages 和摘要缓存；它们不是同一个共享聊天对象。
工具调用返回经 canonical 编码的 JSON 字符串；模型会看到通过原生上下文层投影后的结果，而不会自动加载模型或预测文件全部内容。

## 5. 阶段四：保存什么，如何关联

【源码确认】`Repository.publish` 拒绝重复 artifact_id，限制合法文件名，写 JSON 或复制普通文件；
registry 每条保存 path/sha256/bytes；`resolve` 再验证文件存在、非 symlink 和 hash 一致。
`Repository.event` 向 events.jsonl 追加 time/type/payload 并 flush/fsync。
位置：`memory.py:11/23/34/59`。这是应用层证据仓库，不是框架自动理解的向量记忆。

| 存储层 | 内容与关联 | 等级 |
|---|---|---|
| artifacts/e001.card.json | e001 的科学定义；source 和 parents 提供来源/依赖 | 源码确认 |
| artifacts/e001.a0.* | a0 尝试的 code、validation、execution、runner、stdout/stderr、predictions、model、audit | 源码确认 |
| executions/e001.a0/ | 原始 input/output 和运行日志；与发布产物是不同副本 | 源码确认 |
| artifacts/e001.analysis.json / memory.json | 确定性比较与紧凑结构化历史；被下一轮读取或嵌入 | 源码确认 |
| private-data/ | 划分协议、特征分区及标签；不整体给 Agent | 源码确认 |
| opencollab/000_planner.json 等 + .journal | Session 原始 messages、状态、usage；用于持久化/取证 | 配置确认 |
| opencollab/orchestration.jsonl | Workflow/模型/工具/上下文事件；含 run_id、aid、step、timestamp | 配置确认 |
| events.jsonl | EDMA 实验接纳、执行、审计、恢复、预算与选择事件 | 配置确认 |
| selection.json / final-* / summary.json / report.md | 最终冻结选择、独立评价、外部交付与汇总 | 源码确认 |

【源码确认】Trace 的框架外层在 `opencollab/adapters/trace.py:244`：timestamp/run_id/aid/role/type/payload/metrics。
`_session_run_trace.py:84` 的 llm_call 保存响应文本、工具调用参数、usage、模型身份及时间信息；
`tool_execution_runtime.py:560` 的工具 Trace 结果超过 4,096 字符时保留头尾，参数序列化也可能被界限化。
这类 Trace 截断只是日志体积控制，不是给下一个 Agent 的 LLM 摘要；不能据截断日志认定原始工具结果已经丢失。

【配置确认】主样本 Trace 包含 workflow_phase 14、workflow_log 4、workflow_agent_started 9、session_terminal 9、
llm_call_started/llm_call 各 13、tool_exec 15、context_shaping 13、session.history_compaction 9。
最后一种是策略/阈值配置事件，**不是九次已执行压缩**。真实事件计数见 trace-facts.json。

【源码确认】跨层关联靠 run_id + aid + step/tool_call_id，以及 `eNNN.aM`、card_id、split_id、code_sha256、registry hash；
没有一个 ID 能单独替代所有身份。例如 e001 是实验，e001.a0 是实现尝试，aid=1 是一次模型会话。
业务角色应按 `workflow_agent_started` 的 label 与 aid 联接（`opencollab/application/workflow.py:384`），
不能只看 role 字段；样本 llm_call 的 payload.role 可是模型名 glm-4.6v，而非 Planner/Executor/Auditor。

【尚未验证】Trace 并非每次 Provider 实际请求 messages 的完整无损镜像；Session 留存的是原始历史，发送前可能被改写。
本轮可以从代码和事件定位构造路径，但不能从每一份公共 Trace 唯一重建所有发送字节。
公开摘录把 code.py 改名为 code.py.txt，且剔除了模型与私有目录，原 registry 记录仍描述完整私有运行；
不能直接在摘录上调用 resolve/verify_all 并假定完全可恢复。

## 6. 阶段五：到底有没有真正上下文压缩

### 6.1 六种不同机制

| 机制 | 实际实现 | 是否 LLM 生成摘要 | 等级 |
|---|---|---|---|
| 字段筛选/截断 | planning_context 的列数、Top-N、history[-10:]；read_evidence 的 32KB 拒绝 | 否 | 源码确认 |
| 固定自然语言说明 | continuation_directive、规则 Prompt、analyze 的 interpretation | 否，是程序模板 | 源码确认 |
| 结构化记忆提取 | memory_snapshot 从可信状态构造 dict、发布 eNNN.memory.json | 否 | 源码确认 |
| 文件引用 | available_evidence / evidence_ids，仅携带 ID 时不自动装载内容 | 否 | 源码确认 |
| 外部存储与检索 | Repository + read_evidence；按精确 ID 读取，不是语义搜索 | 否 | 源码确认 |
| 模型输入历史投影 | 原生 per-tool cap / clear / snip / AutoCompact | 只有 AutoCompact 的实际模型调用是 | 源码确认 |

【源码确认】原生调用链：`_session_run_completion.call_llm:515 → _shape_and_trace:16 → ShaperPipeline.ashape_with_report:230`。
`bootstrap/container.py:339` 组装顺序为 PerToolResultBudgetShaper → ToolOutputClearShaper → OldHistorySnipShaper → AutoCompactShaper。
前者默认每个工具结果 16,000 **字符**，不同于 Token 预算；clear 仅作用于允许清理的工具名，不能假定所有 EDMA 自定义工具都同等适用。
`reactive.py:185` 明确 old_history_snip 不调用模型。操作作用于请求视图，state.messages 和持久化原始历史保留。

【源码确认】EDMA 确实使用框架的 LLM 摘要能力：
`AutoCompactShaper.ashape:333 → _asummarize:302 → ReadTimeSummarizer.asummarize:136 → _complete:159 →`
`container._build_summarizer/_bounded_complete:140/205 → runner._invoke_summary:905 → LLM.complete`。
压力阈值、保留最近工具交换、可安全折叠区间与已有缓存决定是否实际请求模型。

### 6.2 LLM 摘要的输入、Prompt、输出与成本

【源码确认】输入不是 Experiment Card Schema，而是可压缩的消息片段 `list[dict]`，按工具交换成组，
`compaction_prompt.build_summary_request:145` 在片段之后追加摘要指令。
Prompt 定义在 `NO_TOOLS_PREAMBLE:26`、`BASE_COMPACT_PROMPT:47`、`get_compact_prompt:83`：不使用工具、
整理用户目标、概念、文件、错误、解决过程、待办和当前任务等九节。
返回约定为文本包裹的摘要；`format_compact_summary:90` 提取摘要正文，**没有 JSON 输出 Schema或事实核验器**。

【源码确认】成功摘要可附 transcript 路径并缓存；再次投影相同旧前缀可复用缓存（reactive.py:344）。
摘要失败可能退化为有界原始文本 excerpt（compaction_summary.py:216），它不是成功的 LLM 摘要；
预算/取消类异常不能当作正常 fallback 隐藏。大段内容还可按安全分组分块摘要（:181）。
摘要是模型输入里的替代消息，不是将 summary.json 或 e001.memory.json 重写为模型笔记。

【源码确认】模型沿用当前 Agent/注入的 LLM，无另配摘要模型路由；summary_complete 指定 temperature=0。
`_invoke_summary:914/947/952` 执行预算准入、计入 usage 并打 `purpose=summary`，因此不能认为摘要免费。
常规 usage 和摘要 usage 需分别计数，而不能把所有 context_shaping 当作模型调用。

### 6.3 真实触发与未触发

【配置确认】T1-r1-multi：全部 13 条 context_shaping 的 rung 都是 none，无 summary 模型调用。
Planner/Auditor 走 ctx.agent(schema=...)，没有 EDMA 的 RunControl.history_trigger_tokens 注入，其历史阈值为 95,000/71,250。
Executor 走 agent_run + RunControl，按任务配置使用 8,000/6,000；三个短执行会话均未触发压缩。
所以不能说本样本 Multi 的角色交接用了 LLM 摘要。

【配置确认】T1-r1-single：history trigger=8,000，target=6,000；29 条 shaping 记录为 none 2、old_history_snip 13、auto_compact 14。
但真实 `purpose=summary` 仅 **一次**：模型/provider_model=`glm-4.6v`、thinking=false，
输入 5,153、输出 683、合计 **5,836 Tokens**，缓存读取 4，Provider 报告 reasoning_tokens=0。
第一次 auto_compact 记录估计输入由 8,312 降为 4,520；这是框架估计，不是实测账单 Token 的差。
17 条 llm_call 中 1 条为摘要，不能把 14 条 AutoCompact 投影计为 14 次付费摘要。

【配置确认】对原始 30 个已结束归档的只读计数发现 11 条 summary llm_call，全部位于 Single；Multi 为 0。
这说明现有运行已经出现真正的 LLM 摘要，但主要是持续单 Session 的内部历史管理，不是专门设计的 Planner→Executor 摘要协议。
计数与逐运行清单见 trace-facts.json；中断运行的公共摘录不能证明不存在未返回或未归档的请求。

【推断】14 次 AutoCompact/1 次摘要与已实现的缓存前缀复用一致；尚不能仅凭 rung 次数计算“摘要质量提升”或节省了多少语义冗余。
补充样本自审曾出现与真实 MAE 不一致的数字，但本轮没有证据证明错误由摘要造成；不作压缩的因果归因。

## 7. 阶段六：Auditor 的输入、检索与证据校验

【源码确认】`Controller.audit_context:453` 动态构造 task、card、完整代码正文、last_validation，
current_artifact_ids、required_pass_citations、current_metadata_reads、父实验参考、最近十条简表、evidence_ids 及反馈。
`workflow.py:189` 把 `AUDITOR + canonical(audit_context())` 交给新 Session 的 ctx.agent(schema=...)，
实际工具是 read_evidence + 框架 structured_output。
它不读取 Executor 完整历史、自评或未归档推理；输入中有 Executor 的代码和测量证据，不是“完全不看 Executor 的任何信息”。

【配置确认】002_auditor 的首条 user 消息 11,870 字符，已经加载 code 和 validation，
随后在同一模型工具调用轮读取 `e001.a0.execution.json`、`e001.a0.runner.json`，再调用 structured_output 提交 PASS。
这是真实按需取证，不只是 Prompt 建议；工具结果进入 Auditor 自己的 Session。
依据：[002_auditor.json](../live-edma5-formal/T1-r1-multi/opencollab/002_auditor.json)、[审计产物](../live-edma5-formal/T1-r1-multi/artifacts/e001.a0.audit.json)。

【源码确认】检索链：`ControllerTool.read_evidence → Controller.read_evidence:498 → Repository.resolve:59 → read_text`。
它接受精确 artifact_id，不接受任意文件路径。允许当前证据、已结束实验历史及 task/profile；拒绝 .csv/.joblib、超出作用域及大于 32,000 字节的文本。
读取成功把 ID 加入 audit_reads，JSON 由 ControllerTool 解析后包装为 `{artifact_id, content}` 再 canonical 返回。
没有按字段/行分页、关键词检索、向量检索或自动相关性排序；“完整读取某个合规小文本”与“只传引用”是两个步骤。

【源码确认】有些权限与 Schema 不完全相同：read_evidence 可允许历史实验的文本，但 audit_schema(evidence_ids) 的引用白名单来自 current_evidence。
“可读到”不保证“允许作为本轮 findings 引用”。evidence_ids 中即使列了 predictions/model，也仍会被读取工具的扩展名规则拒绝。
Executor 的固定提示提到 read_evidence，但 Multi Executor 实际仅暴露 run_candidate；不能据提示文字宣称它有该检索工具。

【源码确认】审计结构包含 verdict/findings[{claim,evidence}]/next_action，并强制 issue、reviewed_artifacts。
`audit.py:1 verify_audit` 校验结构、非空 claim、引用子集、确定性失败不能被 PASS 覆盖；
`Controller.audit:600` 验证文件 hash；`:604` 要求 execution/runner 两项确实读过，并引用当前代码、验证、执行、Runner 四项。
但语义上“引用内容真的支持 claim”没有确定性证明。位置：`contracts.py:244/270`、`application.py:590`。

## 8. 阶段七：Controller 用什么作决策

【源码确认】接受条件是 `audited.verdict == PASS AND last_validation.passed`，不是模型最后一句自然语言。
task、Card、实际运行配置、指标和引用完整性是可信约束，Auditor 不能修改 Validator。
issue=scientific 强制拒绝，issue=disagreement 保持证据不足；next_action 进入证据/代码修复反馈，而不是被当作可执行脚本。

【源码确认】主要分支如下，均受时间、Token、实验机会及全局恢复数约束：

| 情况 | 返回/状态与后继 | 代码 |
|---|---|---|
| 规划非法/重复/预算不足 | 拒卡、记录 recent_plan_rejections；达到上限停止 | application.py:193；workflow.py:127 |
| 执行/确定性验证失败 | reject_failed_execution；有限代码修复或关闭失败实验，不靠 LLM 改判 | application.py:550；agents.py:179 |
| 确定性通过但遗漏证据 | evidence_repair；冻结原代码/产物，重做审计，不重训 | application.py:628 |
| 实现问题且有额度 | repair；增加 attempt、传 audit+validation 反馈和 previous_code | application.py:679 |
| 科研错误/有据分歧 | 关闭失败，不把新科学假设伪装为代码修复 | application.py:629/679 |
| 验证与审计通过 | accepted，记录可信 value，加入 history | application.py:656/692 |
| 下一轮/结束 | analyze + memory_snapshot；实验/失败上限或预算停止 | application.py:709；workflow.py:112/210 |
| 最终交付 | 最佳 accepted 验证值选型冻结，再做 Holdout/外部预测 | application.py:728；experiments.py:6 |

【配置确认】e001 的 PASS 附四项必需引用，Controller 接受其验证值并发布 e001.analysis.json、e001.memory.json。
下一轮 Planner aid=3 的输入 history 长度为 1，并获新增 card/code/execution/runner/validation/audit/analysis/memory 等 ID；
e002 的 parents=[e001]，选择 hist_gradient_boosting 的假设引用了前轮误差观察。
**已存历史不等于加载历史聊天**：它收到的是新构造的结构化摘要和按需可读的产物。

【源码确认】analyze 按 accepted 的可信 value 和指标方向选择，不使用 Auditor 自称的性能提升。
最终 selection_frozen 后才访问 Holdout；`final_evaluation` 完成后不再进入规划循环。
Runtime observation 和 BudgetDecision.final_prompt 为持续 Session 重申当前状态（workflow.py:43；application.py:513），
属于 Python 动态指令，不是 LLM 生成式长期记忆。

## 9. 表示、传输、存储及框架/应用边界

| 对象 | 表示 | 传输 | 保存 | 等级 |
|---|---|---|---|---|
| 角色规则 | 自然语言常量 | system 或 user Prompt，位置依调用 API 不同 | 源码、Session 消息 | 源码确认 |
| Card / 审计结论 | Schema 限定的 JSON / Python dict | structured_output 函数调用→捕获→Controller | artifacts 与工具 Trace | 源码确认 |
| 共享实验状态 | Controller 内存对象 | Python 直接引用，不是 Agent 共享对话 | 事件、Card、memory/analysis 快照，非完整运行状态快照 | 源码确认 |
| 工具证据 | 文本或解析后的 JSON | read_evidence → JSON 工具返回 | 文件原文、Session tool 消息 | 源码确认 |
| Artifact Reference | 字符串 ID + registry hash | Prompt/工具参数中的引用 | registry、各 Card/审计字段 | 源码确认 |
| Session 历史 | 有序 message 列表 | 同一角色后续模型请求的投影视图 | snapshot/journal；不自动跨角色复制 | 源码确认 |

【源码确认】OpenCollab 负责 Session 创建/模型交互、结构化 capture/correction、Tool 调用、原生预算与历史投影、Trace/持久化。
EDMA 负责数据画像/划分、科学 Schema、Controller 状态机、训练 Runner、Validator、产物权限与索引、实验分析和业务报告。
OpenCollab 不会自动知道 e001.a0.validation.json 是可信评分，EDMA 的 memory_snapshot 也不是框架替它学习出来的记忆。

## 10. 对后续 A/B/C 方案的可实现性评估（不实施）

【源码确认】现有系统不是纯 A、B、C 之一：Multi 是结构化交接+外部证据读取；Single 是相同实验工具+外部记忆+原生按需压缩。
直接把现有 Single/Multi 当成三个信息策略的对照，会混入角色组织、Session 数量、权限和历史触发阈值等变量。

| 方案 | 当前基础 | 需要调整的具体模块 | 限制与公平性 | 等级 |
|---|---|---|---|---|
| A 完整上下文传递 | 原始 Session.messages 与文件已归档，但当前不跨角色传完整历史 | workflow 的交接构造器；受控 Session 历史读取/序列化；工具调用结果配对与长度准入；对应 Prompt | “完整”须限定合法信息；不得传 Holdout、凭据或后验报告。若 Auditor 也读 Executor 自评，就改变了独立审计定义，需明确为另一设计 | 推断 |
| B LLM 生成式交接压缩 | 原生 ReadTimeSummarizer 已能压缩同 Session 历史，且有实测调用 | 新增应用层 handoff compressor/接口；明确输入域、输出事实与证据 Schema；接 Workflow；计入同一总预算并验证输出 | 不能把已有单会话摘要当成已实现角色间摘要；需固定摘要触发、模型与失败策略，记录摘要输入/输出和单独 usage | 推断 |
| C 结构化记忆+按需检索 | memory_snapshot、immutable Repository、read_evidence 已有实质基础 | 抽取统一交接接口；统一角色可用检索权限；增加字段/分块读取、来源与证据引用契约、记忆去重及消费日志 | 当前记忆 experiments 不按总字节限额；profile/history/memory 可重复传；32KB 整文件限制与引用白名单不一致需要明确处理 | 推断 |

【推断】最小实验改动应只改变交接信息策略，冻结角色、工具、任务、可见数据、验证规则、总预算和模型；
记录每条交接的输入字节/估计及实测 Token、实际读取证据、摘要成本、遗漏或错误字段，不能只比较最终准确率。
角色内原生 shaping 应固定或作为另一明确变量，否则 A 也会被内部摘要，B 也可能再次被压缩。
“保存文件并可检索”不等于模型实际利用了它；按 read 调用/引用和可核查结论分别评估。

## 11. 能力、缺口与建议

【源码确认】已经实现：带证据来源的 Card、阶段独立 Session、确定性验证、可验证 ID/hash、结构化历史、精确 ID 按需读取、
原生压力管理/LLM 摘要、有限证据修复与失败路由；这些是现有能力，不需要重新造一个记忆框架。

【源码确认】尚非现有能力：统一跨角色全文/摘要交接策略开关、科学事实型摘要 Schema、语义检索/分块分页、
摘要结论自动对照可信指标、按实验价值规划的长期记忆检索器、完整崩溃恢复协议。
memory_snapshot 是从当前内存重建，Repository.__init__ 加载 registry 不等于重建 Controller.history/current/seen。

【推断】优先改进建议：

1. 定义 `HandoffEnvelope`，分别装 task约束、实验状态、可信 metrics、带版本来源的 claims 和 evidence_refs；三个策略只替换可变上下文部分。
2. 减少 planning_context.history 与 memory.experiments 的重复字段，设置显式字节/Token 预算；保留精确可信指标，不让模型摘要重写数值真值。
3. 为证据读取增加受控 JSON 字段或稳定 chunk ID，保持 hash、作用域和可引用 Schema 一致；不要向 Agent 开任意文件访问来绕过 32KB。
4. 区分“已存”“已列为可读”“真正读过”“实际引用”“引用支持结论”五类状态；当前 audit_reads 只能证明工具成功返回，不能证明模型理解。
5. 原生摘要与应用层结构化记忆分别计量；给摘要结果记来源范围和是否 fallback/cache，避免以 auto_compact 次数代替真实模型请求数。

【尚未验证】上述建议没有实现、没有 A/B/C 新运行，也没有证明哪种信息策略更好。
本轮未访问活跃消融任务、未运行应用/模型/测试、未修改生产、旧实验、配置、账本或公开 Issue。
生成式摘要的语义保真、任意特征泄漏的完备检测、Provider 内部上下文及跨平台行为均不在本次已验证范围。

## 12. 关键源码定位索引

以下每项为【源码确认】，路径相对仓库根目录；完整起止行号见 source-index.json。

| 路径 | 符号和行号 | 对应信息环节 |
|---|---|---|
| examples/evidence-driven-experiments/src/edma/workflow.py | make_workflow:13；experiment_workflow:17；Planner:117；Executor:153；Auditor:189；run_with_opencollab:246 | 确定性编排、阶段 Prompt、Session |
| examples/evidence-driven-experiments/src/edma/agents.py | PLANNING_RULES:8；EXECUTION_RULES:27；AUDIT_RULES:38；AUDITOR:73；ControllerTool:103；execute_with_runtime:160 | 固定规则、工具 Schema 与状态传输 |
| examples/evidence-driven-experiments/src/edma/application.py | initialize:38；planning_context:52；memory_snapshot:121；accept_plan:193；execute:289；audit_context:453；read_evidence:498；audit:590；final_evaluation:728 | 主 Controller 信息生命周期 |
| examples/evidence-driven-experiments/src/edma/contracts.py | Task.public:179；CARD_SCHEMA:183；AUDIT_SCHEMA:244；audit_schema:270；experiment_card_schema:314 | 数据契约与输出格式 |
| examples/evidence-driven-experiments/src/edma/memory.py | Repository:11；publish:34；resolve:59 | 持久化和身份 |
| examples/evidence-driven-experiments/src/edma/data.py | profile_frame:44；prepare:122 | 数据理解与隔离 |
| examples/evidence-driven-experiments/src/edma/execution/runner.py | DockerRunner.run:159；config:191；stdout/stderr:247；runner.json:293 | 代码、配置与运行记录 |
| examples/evidence-driven-experiments/src/edma/execution/worker.py | main:134；预测:245；execution.json:286 | 训练产物 |
| examples/evidence-driven-experiments/src/edma/validation.py | validate:46；score:15 | 确定性信息来源 |
| examples/evidence-driven-experiments/src/edma/audit.py | verify_audit:1 | 引用与结论校验 |
| examples/evidence-driven-experiments/src/edma/experiments.py | analyze:6 | 最佳方案与比较 |
| opencollab/bootstrap/_workflow_runtime_session.py | build_workflow_session:327 | 独立 Session 构造 |
| opencollab/application/workflow_structured.py | _run_structured_agent:70；_forced_structured_commit:176；_carry_exploration:243 | 结构化捕获/纠正 |
| opencollab/application/_session_run_completion.py | call_llm:515；_invoke_summary:905 | 实际请求视图及摘要费用 |
| opencollab/bootstrap/container.py | _build_summarizer:140；_build_default_shaper:339；运行接线:540 | 压缩器配置 |
| opencollab/application/shaping/reactive.py | OldHistorySnipShaper.shape:196；AutoCompactShaper.ashape:333；_cached_prefix_view:344 | 确定性裁剪与缓存摘要 |
| opencollab/application/compaction_summary.py | ReadTimeSummarizer:81；asummarize:136；_fallback:216 | LLM 摘要与失败退化 |
| opencollab/application/compaction_prompt.py | BASE_COMPACT_PROMPT:47；get_compact_prompt:83；build_summary_request:145 | 摘要 Prompt 和输入 |
| opencollab/application/_session_run_trace.py | _shape_and_trace:16；record_llm_trace:84 | 压缩与用量可观测性 |
| opencollab/application/tool_execution_runtime.py | trace_payload:560；tool_result_message:586 | 日志截断与真实工具消息的区别 |
| opencollab/adapters/trace.py | Tracer.log_step:244 | 原生 Trace 文件 |

【配置确认】报告、图及两份索引在同一新增目录中；没有将调查材料推送到 GitHub。活跃消融实验保持不受本轮控制或检查。
