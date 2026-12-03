# OpenCollab 深度可靠性审查报告

日期：2026-12-03。范围：Session FSM、Resume/Restore、Scheduler/预算、取消与资源所有权、工作区生命周期、Trace 完整性。所有验证离线执行，本报告没有依赖真实模型响应。

交付更新：审计完成后，用户另行授权将报告及复现证据发布到现有 GitHub 分支。下文“未提交或推送”等记录描述审计执行阶段，仍按原事实保留；本次交付不包含向上游提交 Issue、评论或 PR。

## 1. 结论与计数口径

确认 **4 类在 main 和本次审计的 PR #281 上均可复现的正确性缺陷**：

| 排序 | ID | 问题 | 严重性与适用边界 | 证据 |
|---|---|---|---|---|
| 1 | C1 | 关闭原生模型传输时被取消，关闭操作永久失去可继续的所有者 | P1，条件是关闭过程确实被中断；影响生命周期正确性 | 原生 OpenAI/httpx 路径、两类取消触发、直接客户端及 Session 复现 |
| 2 | C2 | 工作区池释放期间取消新准入，遗留未登记的本地工作区 FD | P2，重复发生可耗尽进程 FD；限非隔离且没有借入环境的分支 | 原生 LocalEnvironment + Event 时序，三次重复及一文件原型对照 |
| 3 | C3 | 临时文件创建失败或名称被替换后，清理删除非自有文件 | P2 基线，实际损失取决于文件；不是常见 UUID 碰撞的概率断言 | 三个真实临时文件用例；历史 PR #19 已有同类，不能声称首次发现 |
| 4 | C4 | Tracer 能写入的完整大记录，重开时无法恢复序号 | P2，影响同一 Trace 文件的恢复 | 128 字节对照通过；1,100,000 字节合法记录稳定失败 |

这些是**缺陷类别**，不是失败测试条数。最终 17 个审计用例在 main 为 11 失败、6 通过，在 PR281 为 10 失败、7 通过。失败是“应当成立的正确性断言被被测框架违反”的红色回归证据，不能说测试全绿。一个类别包含多个触发方式，因此不把 10 条失败包装成 10 个 Bug。

另外确认一个并发关闭提前返回现象，但 PR281 的锁已覆盖，归为 R1，不计入上述四类。此前 Schema + RunControl 候选继续保留为 F1，属于接口组合需求，不计入正确性 Bug。

**最值得优先反馈：C1。技术含量最高、影响范围最广的也是 C1**，因为它跨 Session、共享模型引用、原生客户端、取消来源、清理期限和状态报告。C2 是另一个范围更小、定位更直接的候选。严重性是本次工程审查判断，没有宣称安全漏洞等级或已经发生大规模生产故障。

## 2. 基线、环境与已有工作保护

- 当前用户分支 HEAD：5e43e7ed7d6a05e0a79897d930232f9b9dc8041e，分支 feat/evidence-driven-experiments。
- 上游 main：0d041faca476124d27f9e1d8ce9090decbfc166b，OpenCollab 0.9.6。
- 本轮重新获取并运行的 PR281：**fb19c2d3af8bf202366bec20787c6a6a073b9900**，Draft/Open，397 个提交，286 个变更文件。结束前再次查询时仍为该 SHA。
- 已有未提交检查点使用的 PR281 是 a506850e…，此前第三阶段调查使用过 f439c26c…。它们都不能冒充本次最新版本；旧记录原样保留，最新复验另存。
- Python 3.11.14，WSL Linux；依赖版本见 [environment.json](continuation-20261203/environment.json)。
- 通过 Git archive 导出不可变源码树，离线测试进程打印实际导入的 AUDITED_SOURCE；没有切换或改写用户工作树的核心源码。
- 所有模型返回由现有测试替身提供；外部 socket 连接在测试启动器中被拒绝，允许的网络仅为本地测试服务。原生关闭探针使用 httpx.MockTransport，禁止任何模型请求。

已有 checkpoint、测试和上游记录没有被覆盖。本轮续审文件位于 continuation-20261203。未执行 commit、push、远端修改、公开 Issue/PR、真实模型调用或云资源调用；没有修改网络/代理。

本次提取了 PR281 全部 **286 个文件的聚合 Diff**，逐文件保存并按问题调用链检索。对核心生命周期、存储、预算等模块作了重点函数审查；**没有把“提取完整 Diff”夸大成逐行审过全部 286 文件及其所有组合**。这是后文未覆盖范围的一部分。

## 3. 架构与核心调用关系

依赖方向保持 bootstrap → adapters → application → domain：

- domain：SessionState、SessionPhase、待完成工具批次、预算与调度值对象。
- application：Session/运行循环、Scheduler、Workflow、RunControl、异步取消及清理用例，通过 Ports 调用外部能力。
- adapters：原生模型客户端、SessionStore、Tracer、本地文件、Git 工作区、Docker、VM。
- bootstrap：构建 Session/工具/运行环境，明确模型和工作区所有权，负责 SDK 边界最终清理。
- sdk：外部调用入口和结果结构；最终状态不能只由某个内层 Task 是否结束来决定。

关键路径：

1. SDK/bootstrap 构建运行时 → Session.add_user_message → Session.run_loop → SessionRunUseCase → Provider/工具 → Autosave/Trace。
2. Scheduler 管理公开 turn、子角色与消息投递，维护实际用量、活跃租约与清理任务。
3. WorkflowContext 先获取预算与并发许可，再创建 Session；执行结束后，清理完成才应释放额度和工作区。
4. Session.aclose / LLMClient.close 负责模型传输；WorktreePool 和环境负责文件、进程及工作区；这些所有权不能互相替代。

[源码索引](continuation-20261203/source-index.json)提供 main 与最新 PR281 共 54 条模块记录，包含精确函数行号和不可变源码链接。

## 4. Session FSM

当前源码没有一个名为 RUNNING 的统一阶段，而是十个具体阶段。正常转换来自 domain/session.py:47、:77：

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> PRECHECK
    PRECHECK --> CALLING_LLM
    PRECHECK --> STOPPED
    CALLING_LLM --> HANDLING_RESPONSE
    CALLING_LLM --> STOPPED
    HANDLING_RESPONSE --> EXECUTING_TOOLS
    HANDLING_RESPONSE --> AUTOSAVING: 空结果重试
    HANDLING_RESPONSE --> DONE: 文本完成
    HANDLING_RESPONSE --> STOPPED
    EXECUTING_TOOLS --> AUTOSAVING
    EXECUTING_TOOLS --> AWAITING_EVENTS: 延迟子任务
    AWAITING_EVENTS --> AUTOSAVING
    AUTOSAVING --> PRECHECK
    AUTOSAVING --> DONE: 已接受提交
    DONE --> IDLE: 新 turn
    STOPPED --> IDLE: 新 turn
    ERROR --> IDLE: 新 turn
```

fail/cancel 可以从任意阶段转为 ERROR/STOPPED，图中没有逐一绘制这些紧急边。set_phase 是恢复、调度出生及测试所用的非校验入口，不能把它与受校验的 transition_to 混为一谈。

DONE 保留完成答案；STOPPED 保留预算、步数、上下文等正常保护原因；ERROR 保留未处理错误。新 turn 重置 turn-local 状态，**不重置生命周期 Token 和 step 上限**。已完成答案的只读重取与接受新工作不同，避免错误重复终止记录。

现有 FSM、恢复及终止测试执行后，没有建立新的独立 FSM 转换缺陷。不能因此宣称所有状态组合都已被证明正确。

## 5. Resume/Restore 数据流

主要位置：application/session.py:528 restore、:647 _normalize_interrupted_snapshot_state、:818 _publish_restored_state；adapters/storage.py 的 SessionStore。

```text
Snapshot + 已完成 Journal
    → 存储校验 / 序号与锁
    → 构造新的 SessionState
    → 恢复消息、计量、turn 边界、pending 行及原生历史
    → 规范化不能跨进程保留的执行阶段
    → 发布给原有共享 state 对象
    → 恢复 autosave 跟踪 / 后续执行
```

已核验的约束：

- 活跃 turn 或未完成清理期间，restore 应拒绝，避免在运行中替换 state。
- 进程内 Provider/工具协程不能随快照恢复；相应中间阶段回到 IDLE。
- AWAITING_EVENTS 保留恢复路径；无法继续的 pending 子结果被显式标为失败，并闭合工具协议。
- 已接受的提交可在执行/保存中断后恢复为完成；不能简单当成没有结果重跑。
- Token、step、预算保护及 turn 范围需要保留；旧快照的保守默认不应新增预算授权。
- base JSON 不一定是完整终态，读取必须回放 journal。
- 多写者不仅要串行化磁盘写，还要在模型/工具副作用开始前识别过期的可写 Session。

main 已有序号冲突保护，但 PR281 在可写 Session 认领、过期执行拒绝、手动保存失败恢复和导出序号方面进行了大量增强。这些归入**已有修复方向**；最新分支相关现有测试已在扩大 sweep 中运行，不重新包装为本轮发现。

尚未完成跨真实进程崩溃、断电、不同文件系统和所有导出格式组合的验证。

## 6. C1：取消关闭导致原生传输永久失去回收路径

### 定义、位置与触发

- main：application/session.py:271 Session.aclose。
- PR281：同函数位于 :303；新增锁并没有消除以下取消问题。
- 两版本：adapters/llm/client.py:268 LLMClient.close。
- application/session_lifecycle.py 的 close_session_resources 会在有界等待后取消未结束的 close Task，因此不要求外部用户主动取消才能触发。

调用链为 Session.aclose → LLMClient.close → OpenAI AsyncOpenAI.close → httpx.AsyncClient.aclose → transport.aclose。[依赖实现摘录](continuation-20261203/native-close-source.json)保存了实际安装版本的关闭代码。

### 实际与预期

关闭进入可等待的 transport 后，施加调用方取消或清理期限。Session 已设置 _llm_closed，LLMClient 也已设置 _closed；Session 将 CancelledError 缓存为关闭错误。原生 httpx 同样在等待传输关闭前更新客户端状态。之后重新关闭，不能让原传输继续完成。

预期不是吞掉调用方取消，而是保留独立、可等待的关闭所有者，直至真正关闭或明确保留失败。不能把“关闭已发起”当成“资源已经关闭”。

### 复现强度

- 两个受控 Provider 用例覆盖 Session 取消和 close_session_resources 期限。
- 两个原生 OpenAI/httpx 用例使用实际框架客户端；传输持有一个真实合成文件资源，取消后资源仍开着，重复 Session.aclose 无法关闭。
- 一个直接 LLMClient.close 用例表明，只改 Session 的关闭标志仍不足以修复公开原生客户端。
- 原始关闭路径在 main/PR281 各三次独立运行中稳定违反断言；没有模型请求。
- 测试 finally 自行回收合成资源，不向用户环境遗留泄漏。

原生链路探针注入的是可取消的自定义 httpx Transport，其关闭阶段持有合成资源。这验证了原生 SDK 组合下的所有权缺口，不等于证明默认 httpcore 在每种网络关闭中都会被同样中断，也没有测量其线上发生频率。

### 原型与风险

单纯增加锁不足；PR281 已有锁，取消缺陷仍存在。仅把 closed 改回 False 也不足，底层 SDK 客户端状态已经变化。

本轮仅在 pytest 插件中试验“保留并 shield 一个关闭任务、向 pending cleanup 暴露、保留真实关闭错误”。原型 V1 能通过六个关闭探针，却破坏了已有测试要求的 CancelledError 对象身份。失败记录和 V1 源码均保留。V2 将传输自身产生的异常作为 owner 结果保留，再向调用方重抛：

| 原型 V2 验证 | main | PR281 |
|---|---:|---:|
| 六个关闭边界探针 | 6 通过 | 6 通过 |
| 现有模型/快照生命周期测试 | 39 通过 | 41 通过 |

这只证明修复方向对已测场景有效，**不是可直接合并的完整生产补丁**。仍需全 SDK、晚到用量、观测事件、持久化与工作区延迟释放回归。关闭永不完成时，边界等待仍须有界并保留所有者，不能无限卡住调用方。

## 7. C2：非隔离池准入取消遗留工作区 FD

位置：adapters/worktree_pool.py:83 acquire。两个版本该文件一致。

触发时序：

1. 创建 WorktreePool(use_worktrees=False)，没有借入 base_environment。
2. 一个已发放环境的清理正在执行，pool.release 标记释放中。
3. 第二个 acquire 先创建真实 LocalEnvironment，打开根目录 FD，再在 _begin_acquire 等待。
4. 取消第二个 acquire；该实例尚未登记到 _envs。
5. release 结束后，该 FD 仍开放，无池内所有者负责关闭。

探针只用 Event 延迟一次原生清理，并记录实际构造的 LocalEnvironment；用 fstat 证明确有打开的描述符，不是只看一个 Python 标志。借入环境分支和隔离 Git 工作区分支不应无依据地扩大归因。

对 main 和 PR281 分别独立重复三次，每次一个缺陷断言失败，四个资源所有权对照通过。对照还覆盖自有/借入环境、VM SQLite owner、关闭池不占用容量，以及构造失败后的准入计数回滚。

独立导出副本中的一个文件原型把创建移到准入后，并在构造失败时归还 in-flight 计数。**五个测试连续三次全部通过**；[代码差异](continuation-20261203/raw-results/pool-admission-prototype.patch)保留。用户工作树核心代码没有修改。

完整修复还需检查 finish 阶段取消、release generation 变化以及其他 backend；不能只挪一行而忘记构造失败计数。

## 8. C3：临时文件所有权错误

位置：adapters/_env_local.py:201、:226、:240。

三个测试分别表明：

- write_temp_file 在真正独占创建成功前把路径加入 _temporary_files。若已有文件导致创建失败，cleanup 仍删除那个从未属于自己的文件。
- 一个合法创建的临时文件被移走，原名称出现另一个普通文件后，remove_file 删除新文件。
- cleanup 同样按名称删除这个非自有后继。

均在合成临时目录中执行，没有读取或操作私人文件。UUID 碰撞被确定性注入，不能说随机碰撞常见；后继替换问题不依赖 UUID 碰撞。

这是历史 **PR19 H-40 的同类所有权问题**。PR19 已关闭、未合并；不能称其“已经合并修复”，也不能把这整个类别包装为第一次发现。当前两棵源码树仍可复现，适合保留为补充证据。

建议把登记与实际发布放在同一个受所有权保护的操作中，返回稳定身份；利用现有 unlink_regular_file_durable_at 的 expected_identity 至少拒绝已替换目标。简单在 await 成功后登记也有风险：取消可能在真实写入完成后传播，从而漏记已经生成的文件。更强的 unlink 原子性、inode 复用及并发替换仍需单独设计和验证。

## 9. C4：合法大 Trace 无法重开

位置：adapters/trace.py:24 的 1 MiB 恢复尾窗、:52 _recover_trace_tail、:244 log_step。

写入器接受并完整持久化 1,100,000 字节 payload 的 JSONL 记录；读取并 json.loads 可以证明记录合法、step 为 1。重建同一 Tracer 时，尾窗从该行内部开始，该行被作为不完整前缀丢弃，窗口内找不到 step，于是抛 OSError。

128 字节正常对照通过，大记录在 main/PR281 各三次独立运行中失败。原 Trace 没被证明损坏，问题是写入容量与恢复算法不匹配。

建议按记录边界增量向前扩展恢复范围，或定义一致、明确的写入/读取容量契约，并保留完整证据。不能用静默截断或把合法记录隔离成损坏来凑通过。代价是恢复 I/O、内存上限、超长 UTF-8 行与损坏恢复策略，需要针对性测试。本轮未实施该修复。

## 10. 模块结果、排重与否定性结论

| 模块 | 本轮结果 |
|---|---|
| FSM / 状态恢复 | 未建立新的独立转换 Bug；过期可写恢复等大量修复已由 PR281 覆盖 |
| Scheduler / Token 计量 | 扩大 sweep 覆盖并发租约、父子取消、迟到用量；没有确认新的独立计量 Bug |
| Session / 原生客户端清理 | C1 成立；R1 非取消并发提前返回在 PR281 通过同一探针 |
| LocalEnvironment / WorktreePool | C2、C3 成立；借入环境与 SQLite lease 对照通过 |
| Docker / VM / 原生 Git 工作区 | 源码及适配器测试审查有结果，真实集成受环境限制，不能替代为已验证 |
| Trace | C4 成立；其他 Trace 归属/并发测试作为正常对照 |
| Schema + RunControl | F1 保留，最新接口仍分离；不计 Bug |

排重表：

| Issue / PR | 核实状态 | 与本次关系 |
|---|---|---|
| #283 / #284 | Issue 开启、PR 开启 | Qwen/vLLM 多 System 投影，已在跟进，不新报 |
| #277 / #279 | Issue 关闭、PR 已合并 | Duo Bash 独立执行环境；不是 C2 的本地池准入 FD |
| #276 / #278 | Issue 关闭、PR 已合并 | 新 turn 重新记录 terminal；不重新报告旧问题 |
| #281 | Draft/Open，fb19c2d3 | 已覆盖 R1、可写恢复、诸多预算/期限/工作区修复；C1–C4 实测仍在 |
| #257 | 已合并 | 模型共享引用及快照生命周期修复，与 C1 相关但不覆盖取消关闭 |
| #280 | 已合并 | 观测取消信号、证据等回归修复，未覆盖本次关闭链 |
| #19 | 关闭、未合并 | H-40 与 C3 同类，不能宣称全新 |
| #43 | 关闭、未合并 | OC-113 为 Trace 序号恢复相关历史工作，不等于本次大合法行边界 |

最新查询与旧查询都留在本目录，没有根据标题推断所有修复效果。关键词检索不能证明不存在删除、私有或未索引讨论；最稳妥的首次反馈仍应包含精确版本与复现。

否定性结果：

- “相同额度租约会被按值误删”不成立：_BudgetLease 已使用 eq=False，实测身份保留。
- “预算没有用满就是 Bug”不成立：输入预留和输出空间同样受硬限制。
- 一次 main 扩大 sweep 出现 1 秒 GenerationTimeoutError；同一节点在 main/PR281 各独立复跑三次通过。保留失败，但不据此宣称新 Scheduler Bug。
- LocalEnvironment 本来就不是进程安全沙箱，不能把宿主 Shell 的文档化能力当成边界逃逸。
- F1 现有公开 Session/快照机制能提供诊断，原先“完全不可观测”的强说法仍被否定。

## 11. 实际测试结果与复现命令

[机器汇总](continuation-20261203/test-results.json)保存全部 42 份 XML 的结果；包括已有检查点与本轮新跑，不能合计成 42 个独立研究任务。

| 检查 | main | 最新 PR281 |
|---|---|---|
| 最终 17 项审计探针 | 6 通过、11 失败 | 7 通过、10 失败 |
| 关闭/Trace/临时文件：12 项，每树独立三次 | 每次 2 通过、10 失败 | 每次 3 通过、9 失败 |
| 池准入及对照：5 项，每树独立三次 | 每次 4 通过、1 失败 | 每次 4 通过、1 失败 |
| 扩大现有测试 sweep | 335 通过、15 失败、15 跳过 | 390 通过、22 失败、40 error、15 跳过 |
| C1 原型 V2 | 6 + 39 通过 | 6 + 41 通过 |
| C2 独立副本原型 | 不改变用户源码 | 每次 5 通过，共三次 |

扩大 sweep 的 main 15 项失败包括 14 个缺少 Linux git 和 1 个上述超时；PR281 的 22 个失败与 40 个 setup error 均对应缺少 Linux git。跳过项按原测试条件保留。没有把这些检查宣称为全通过。原型 V1 的异常身份回归另有 XML，未删除。

通用离线命令，从项目根执行并替换为自己的绝对路径：

```bash
python examples/evidence-driven-experiments/verification/deep-source-audit/run_offline_tests.py \
  --source /path/to/exact-opencollab-checkout \
  --result /tmp/audit-probes.xml \
  /path/to/deep-source-audit/tests \
  /path/to/deep-source-audit/continuation-20261203
```

该命令默认测试未修复版本，预期会保留红色断言。只测试某类时传对应 test 文件或 -k。原型插件通过显式 -p experimental_close_owner 加载，不能与原始结果混为一谈。详细说明见 [README](README.md)。

两个大于仓库单文件上限的原始日志/XML分块保留，索引记录原始长度与摘要；重组工具只做取证文件还原，不是新增运行门禁。

## 12. 建议后续与未覆盖范围

建议先反馈 C1，再考虑 C2；C3 作为历史同类补充，C4 可独立形成较小的 Trace 修复。现有 Schema 草稿保持不变，不与正确性缺陷混成一个大 Issue。

本轮已经完成可用环境下的指定离线审查与取证；仍未完成：

1. 真实 Git Worktree 集成：WSL 无 Linux git，不能用 Windows Git 或伪造替身宣称相同语义。
2. 真实 Docker/VM：复用已有 Docker CLI 检查后，项目 daemon socket 不存在；没有启动容器/虚拟机或更改系统设置。
3. Windows 原生异步/文件锁、macOS、其他 Python/SDK 版本。
4. 跨进程强制崩溃、断电、不同文件系统及长期资源耗尽。
5. PR281 全部 286 文件每一行、所有应用组合和完整仓库全量测试。
6. C1/C2 原型的完整生产化与全 SDK 回归；C3/C4 的正式修复。
7. 四类问题在 EDMA 历史运行中的实际发生频率与量化影响；不把合成复现冒充历史事故。

最终交付包括完整中文报告、英文摘要、候选登记表、双版本源码定位、最新排重材料、复现测试、重复运行、原型反例及通过结果。没有创建公开 Issue、PR，也没有提交或推送本地代码。
