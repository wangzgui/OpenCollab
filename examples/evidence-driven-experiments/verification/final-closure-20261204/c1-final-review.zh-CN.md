# C1 最终定点复核（2026-12-04，北京时间）

## 验收判断

**C1 在本轮固定 main 与最新取得的 PR281 上仍成立；生产候选在指定场景通过。**
未发现需要启动本轮唯一修正机会的明确 C1 回归，所以本轮生产修改为零。
这不等于排除了此前全部回归疑点；不运行新的全量回归，不声称符合上游合并标准。

| 来源 | 实际版本 |
|---|---|
| 工作区起点 | `68c587c15517338e496747dfd0fa40a44ca69a7a`，research/c1-close-validation，初始干净 |
| 上游 main | `0d041faca476124d27f9e1d8ce9090decbfc166b` |
| PR281 | `940973386f1dc875f153b312028c4a0ce9743d9e`，open draft；比用户给出的 792bb539 更新 |
| 生产补丁 | `c2be613124529c093b9693e1b63e53c387c8a3a9`，fix/c1-owned-model-close |

使用现有 Python 3.11.14 / WSL 离线环境与原生 OpenAI/httpx 客户端，合成资源、本地 TCP、Event 调度门。
无真实模型请求、凭据或远程数据。源码独立目录由真实 Git 对象导出；命令见 [commands.json](commands.json)。

## 同条件复现

表中计数是关闭资源断言成功次数，不是模型任务完成率；原版 exit 1 是保留的缺陷观察。

| 场景 | main | PR281 最新 head | 生产补丁 |
|---|---:|---:|---:|
| client-caller | 0/3 | 0/3 | 3/3 |
| client-normal | 3/3 | 3/3 | 3/3 |
| session-caller | 0/3 | 0/3 | 3/3 |
| session-cleanup | 0/3 | 0/3 | 3/3 |
| session-normal | 3/3 | 3/3 | 3/3 |
| socket-gated | 0/3 | 0/3 | 3/3 |
| socket-normal | 3/3 | 3/3 | 3/3 |

63 个原始 JSON 和 stderr 全部保留在 [comparison](raw-results/comparison/)。
正常关闭对照也在两个原版通过，不能声称所有关闭都会泄漏。Socket gated 使用真实本地连接和人为延迟门，
证明特定时序下的资源状态，不估计生产发生率。探针 finally 自行释放测试资源。

Session deadline 的 helper 正确返回 False；后续公开 aclose 缓存取消，不能继续原传输关闭。
直接 LLMClient.close 重试因已设置 closed 标记而提前返回。这是关闭所有权问题，不是把 asyncio 的取消传播本身称为 Bug。

## 源码和修复边界

调用链为 Session.aclose → LLMClient.close → AsyncOpenAI.close → httpx.AsyncClient.aclose → transport.aclose。
PR281 的 Session 关闭锁仍保护一个可被取消的等待；与上次 10a44072 相比，所检查客户端和 lifecycle helper 无差异，
Session 相关差异属于恢复/持久化逻辑，见 [源码差异](close-source-changes-since-last-review.patch)。
因此 PR281 没有覆盖本轮复现的 C1；生产候选仍有实际必要，但不能无检验直接套入其大型 Draft。

补丁保留独立 close owner，等待方用 shield 等待；调用方取消仍传播。Session 引用只释放一次，
资源自身异常及 CancelledError 身份保留。原生客户端自动采用继续关闭能力，旧自定义 Provider 需显式选择，
保留原有依赖取消完成关闭的契约。SDK 清理不取消 close owner，pending 状态仍可观测。
具体设计、候选失败、代价与差异见 [上轮生产设计](../c1-fix-20261203/design.md) 和 [生产补丁](production.patch)。

本轮八个文件的专项及相关测试：**122 passed，0 failed，0 skipped**。
覆盖正常/取消/deadline/重复并发关闭、共享快照、原生传输异常、未完成 owner、真实 TCP EOF、晚到用量和 SDK 清理。
见 [JUnit](raw-results/focused.xml) 和 [运行日志](raw-results/command-1.log)。没有运行完整框架或 EDMA-5。

已有微基准（非本轮重跑）：200 对象、每对象两次关闭、三次重复，client 中位约 4.00→28.00 ms，
Session 14.05→85.67 ms；分别新增 1 和 2 个 Task/对象。测量仅 close 阶段，不能推广到网络延迟或进程 RSS。
[完整原始值](../c1-fix-20261203/results.json) 保留内存分配峰值。不能说没有代价。

## 去重与上游发布

[最新查询](upstream-check.json) 与 [相关 PR 原文](upstream-related.json) 保留公开结果。
PR281 为主要重叠对象且已按当前源码实测。PR257/280 的共享生命周期/请求取消契约不是 close owner 继续关闭；
PR57 的 scheduler 子任务取消、PR21 的 bounded shutdown 返回值、PR74 的工作区描述符、PR239 的候选环境执行资源，
分别属于不同所有权边界；PR84 是时限测试修正，PR48 已关闭未合并。
未找到专门覆盖本复现的重复 Issue。文本搜索不是完备证明，公开提交前仍需再查。

建议提交 [英文 Issue 最终稿](issue-final.md)，但本轮没有公开提交；课程要求的 Issue URL 尚缺。
PR 与 Issue 分开：生产分支和草稿已具备，过去完整回归非绿、超时和差异仍是 PR 合并障碍。

## 仍然存在的限制

关闭永远不结束时只能保留 pending 和所有权，需要仍运行的事件循环；无通用强制物理关闭或进程退出保证。
没有完成 Python/平台矩阵、非默认 task factory、自定义依赖环和最新 PR281 补丁移植验证。
此前 authored-workflow 初始化及历史整合差异未全部定位；此次专项通过不能覆盖它们。
C1 是独立复现确认的框架缺陷，不声称 EDMA 连接异常由它造成，不称安全漏洞。
原始 EDMA 30 次与补偿、报告、Token 账本均保留，不新增研究 Token。
