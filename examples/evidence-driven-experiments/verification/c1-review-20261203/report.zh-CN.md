# C1 技术复核：被取消的模型关闭与后续回收路径

日期：2026-12-03。[英文摘要](report.md)、[新版英文 Issue 草稿](issue-draft.md)、[运行说明](README.md)。

## 1. 最终判断

**值得提交一条范围收窄的 Issue，但本轮不提交。**

建议将问题定义为：

> OpenCollab 自己的有界清理期限会中断正在执行的模型关闭；期限结束后，即使底层已允许继续关闭，再次调用公开关闭接口仍不能完成它。

这比“永久无法关闭原生模型”的表述准确。测试最后能手动回收合成资源，因此不应暗示资源在进程层面不可关闭。调用方取消本身是正常 asyncio 语义；本次关注的是框架主动取消关闭操作之后的**所有权、继续结算与恢复契约**。

建议采用一个 Issue，以 owned Session 的清理路径为主，原生 LLMClient 作为同一调用链的诊断证据。不将其他审计候选混入，也不要求维护者接受某一种 Task 实现。是否将公开客户端的取消策略另行拆分，可以留给维护者。

没有证据将 EDMA 历史连接异常、Token 消耗或生产事故归因于 C1；本轮不作这种因果声明，也不夸大安全影响或发生频率。

## 2. 版本、环境与保存范围

用户分支起点为 085dbb9c5bae62649597c87d49659f5a06f54d29。本轮新增独立目录 c1-review-20261203，旧报告、草稿、原始测试和 EDMA-5 数据均保留。

实际执行三套源码：

| 标识 | Git SHA | 用途 |
|---|---|---|
| main | 0d041faca476124d27f9e1d8ce9090decbfc166b | 当前 main |
| pr281 | fb19c2d3af8bf202366bec20787c6a6a073b9900 | 复核开始时的 PR281 |
| pr281-d156 | d156b5d01c8866c525cb170d56b454ce6e18b032 | 复核中途更新的 PR281，再次完整执行本轮小型验证集 |

PR281 在审查期间前进了四个文件，涉及 authored Workflow 运行和结果记录。已保存实际 Diff；三处 C1 核心关闭实现未变，但没有仅凭这一点推断结果，而是对新提交重新运行了本轮验证。

Python 3.11.14；OpenCollab 0.9.6；openai 2.36.0、httpx 0.28.1、httpcore 1.0.9、AnyIO 4.13.0。完整版本见 [environment.json](environment.json)。

执行树位于独立缓存目录，未改生产源码。导出树的 CRLF 与 Git blob 的 LF 差异已逐文件核验，15 个关注文件经换行规范化后的文本完全一致，见 [source-verification.json](source-verification.json)。不将文本一致误称为原始字节完全一致。

## 3. 最新上游排重

详细材料见 [upstream-review.md](upstream-review.md)、upstream 目录中的原始查询、源码 Diff 和公开讨论快照。

- main 仍为 0d041fac。
- PR281 仍是 Open/Draft；本轮实际运行到 d156b5d0。其 Session 关闭锁可以解决并发等待者提前返回，却没有修复本轮取消场景。
- PR257 已合并，实际引入共享模型引用计数及快照关闭行为。它明确保留“底层关闭自身抛出的异常对象”这一测试要求；不能把这类异常缓存全部删除。
- PR280 已合并。检查了完整 29 文件 Diff，相关内容是请求准入取消上下文的生命周期，不是保留被中断的 close owner。它没有修改 C1 三处关闭实现。
- 七组精确及宽关键词查询，以及当前可见全部 Issue 查询，没有发现确切同类 Issue。可见 #283、#277、#276 分别属于其他问题；#275 的撤回内容不能据现状推断。
- GitHub 连接工具读取讨论时发生传输失败，原始错误留档；随后用公开只读 REST 分别核对三个 PR 的会话评论、行内评论、Review 提交，九个成功响应均为空。失败没有被误记成“没有讨论”。

因此只能说“在本次可见公开材料中未发现确切讨论或重复 Issue”，不能断言团队没有私下讨论，或从未存在删除/撤回的同类内容。正式提交前仍应再次核对活跃的 PR281。

## 4. 实际调用链与更准确的根因

```text
close_session_resources 的有界等待
  → 为 Session.aclose 创建 Task
  → 到期后取消仍未结束的 Task
  → Session.aclose
      → 该 Session 逻辑上释放模型引用
      → LLMClient.close
          → OpenAI AsyncOpenAI.close
              → httpx.AsyncClient.aclose
                  → transport / connection / stream aclose
```

[source-map.json](source-map.json)给出 main、旧 PR281 和新 PR281 的方法行号。核心位置：

- main application/session.py:271；两个 PR281 的 Session.aclose 位于 :303。
- adapters/llm/client.py:268。
- application/session_lifecycle.py 的 close_session_resources。
- bootstrap 的 Agent/Workflow 清理边界调用这些共享机制。

应修正此前过于简单的归因：**在 await 前设置 _llm_closed 并非天然错误**。该字段还用于保证 Session 的共享引用只释放一次。问题是它与原生客户端的开始关闭标志、缓存错误组合后，没有一个保留的操作可以继续完成物理关闭；等待者取消又被记录为持久的关闭失败。

httpx 也在 await transport.aclose 前把客户端状态改为 CLOSED。因此，即使清除 Session 的错误和两个框架标志，下一次 SDK 关闭也可能直接返回，而实际传输没有关闭。本轮通过显式干预测试确认了这一点，不只是源码推测。

PR281 的 Lock 只串行化进入者；Task 在锁内 await 时依然可以被取消。它没有把“调用方等待”和“资源关闭操作”分成两个生命周期。

## 5. 三种取消必须区分

| 来源 | 本轮控制方式 | 观察及处理原则 |
|---|---|---|
| 调用方取消 | 在 close 已进入后，显式取消外部等待 Task | CancelledError 应传播给该调用方；不应自动视为物理 close 自身失败 |
| 框架清理期限 | 让 close_session_resources 的 20 ms 等待结束，走它自己的取消分支 | 返回 False 是正确的“不完整清理”；关注其后是否还有关闭继续路径 |
| 底层自身取消 | Provider.close 直接抛出已知 CancelledError，当前 Task 没有被 cancel | 既有 Session 合同要求保留原异常对象并避免重复关闭；不是本轮主 Bug 的同一来源 |

不能仅凭异常类型识别来源。也不能把所有 CancelledError 吞掉、清空，或者把一个等待者的取消异常当成所有后续关闭调用的终局结果。

一个纯 asyncio 对照显示：普通 close 协程被取消后，释放门并重新执行它可以完成；语言并没有让该合成资源天然不可重试。这个对照说明语言语义与框架状态之间的区别，但**不能单独据此证明任意第三方异步关闭必须支持重试**。

## 6. 独立最小复现

[reproduce_close.py](reproduce_close.py)是独立可执行文件，不依赖 EDMA、数据集、Docker、pytest 或真实认证。它使用真实 Session、原生 LLMClient、OpenAI SDK 和 httpx；MockTransport 的请求入口会直接拒绝模型请求。

主命令：

```bash
PYTHONPATH=/path/to/OpenCollab python reproduce_close.py --entry session --trigger cleanup
```

时序由 asyncio.Event 控制：等到 transport.aclose 进入后，由框架清理期限取消关闭；然后释放门、再次关闭，并在手动兜底清理前记录资源状态。

最新 PR281 的真实输出包括：

```json
{
  "first_close": {"returned": false},
  "second_close": {"raised": "CancelledError", "message": ""},
  "resource_closed_after_retry": false,
  "events": ["transport_close_enter", "transport_close_interrupted"],
  "model_requests": 0
}
```

独立客户端场景第一次传播调用方取消，第二次返回 None，但资源仍未关闭。正常关闭场景则返回且资源已关闭。

CLI 的退出码 1 表示期望清理行为被违反，0 表示资源已关闭。不是将测试程序运行完毕冒充被测清理成功。所有合成文件都在 finally 自行关闭。

## 7. 默认传输与真实回环 Socket 对照

为回应“MockTransport 是否制造了问题”的质疑，另有 [loopback_close.py](loopback_close.py)：

- 使用真实 AsyncHTTPTransport / httpcore / AnyIOStream。
- 只向本机 127.0.0.1 发一个 GET /probe，不访问模型服务。
- 在实际 AnyIOStream.aclose 开始前显式放置 Event 门，随后施加 Task.cancel。
- 观察到再次公开关闭后 httpx.is_closed 为 true，但真实 Socket FD 仍开放，服务端未观察到 EOF。
- 不注入门、不取消的正常对照关闭成功。
- 最后通过保留的原生 stream close 自行回收测试连接。

这比合成文件多验证了一层实际资源，但它仍然是**注入时序的对照**，不是无注入的生产事故复现。不能据此说所有默认 httpcore 关闭都会泄漏，或估算线上发生概率。httpcore 中的 AnyIO shield 也不能被未经验证地当成能抵御任何 asyncio Task.cancel 的保证；本轮仅报告实际执行到的路径。

trust_env=False 仅作用于这个回环测试创建的临时客户端，不修改系统代理、网络规则或其他程序配置。

## 8. 实际验证结果

共 69 个独立子进程验证单元：57 个独立脚本观察、12 次 pytest 运行。不是 69 个独立科研任务或随机模型样本。[统一结果](verification-results.json)、[运行清单](run-manifest.json)及 raw-results 保留每一次结果。

| 检查 | main | PR281 fb19 | PR281 d156 |
|---|---:|---:|---:|
| 最小脚本：Session 期限/Session 调用方/Client 调用方取消，各三次 | 三类均每次未关闭 | 同左 | 同左 |
| 最小脚本：Session/Client 正常关闭，各三次 | 全通过 | 全通过 | 全通过 |
| 默认传输 + 门 + 回环 Socket，各三次 | 每次复现 | 每次复现 | 每次复现 |
| 默认传输无门正常对照，各一次 | 通过 | 通过 | 通过 |
| 10 项根因/反例矩阵 | 3 失败、7 通过 | 3 失败、7 通过 | 3 失败、7 通过 |
| 精选现有模型生命周期、迟到用量、RunControl 清理测试 | 68 通过 | 72 通过 | 72 通过 |
| 同一精选测试 + 旧 V2 原型 | 68 通过 | 72 通过 | 72 通过 |
| 原生期望行为及底层取消身份 + V2 | 6 通过 | 6 通过 | 6 通过 |

三个失败是未修复版本的期望行为回归，不算测试全绿。七个通过项包含正常对照、重置标志/加锁的显式诊断干预，以及明确加载 V2 的挂起 owner 对照；不能将它们全部宣传为未修改框架的成功清理。

精选套件涵盖了一些迟到用量及 Observer 清理控制，所以这两项不再是完全没有运行过的主题；但未覆盖所有“关闭中断 + 正在结算/持久化/释放工作区”的组合。

## 9. 修复设计复核

完整解释见 [design-review.md](design-review.md)。

**为什么不能只重置标志？** 除了 native httpx 的 CLOSED 状态外，Session 引用释放必须幂等。盲目复位可能使共享 owner 计数重复下降，或者允许从已释放引用派生快照。应区分“引用已释放”“关闭进行中”“物理完成”“失败”。

**为什么 Lock 不够？** 它只能串行化，并不保护锁持有者内部的 await。最新 PR281 及直接加锁对照都没有修复取消路径。

**两层都必须各自保留独立 Task 吗？** 不一定。两个公开入口都需要清晰合同，但原生客户端的一份共享 close owner，加 Session 层的幂等引用释放/通知，可能已经足够。其他 Provider 也可能由框架清理器或 Supervisor 保留关闭所有权。不要强制两次物理关闭或重复 owner。

**shield 会不会制造泄漏？** shield 本身不是资源管理。需要强引用、结果消费、pending 状态、终止后移除和限制增长。不能创建无所有者后台任务后便宣称解决问题。

**如果 close 永不完成？** 任意不合作的 Provider 下，无法同时保证有限等待和全部资源已关闭。可以有界返回 incomplete，并交接/保留所有者、限制后续准入；只有 Provider 明确支持时才使用特定 abort。不能把取消 owner 当成默认“清理完成”。

**原始 CancelledError 如何处理？** 外部等待者和底层错误不是同一结果。Python 不保证不同 Task/等待者共享同一个异常对象，但框架已有测试明确要求底层自身关闭异常保留原对象。V1 破坏过这一点；V2 通过将 owner 的底层错误作为结果保留后重新抛出，满足已有测试。不能把该技巧当成唯一实现。

**共享模型、迟到计量、Observer 呢？** 每个引用只释放一次，物理关闭只执行一次；不能先关闭仍服务兄弟快照或迟到响应的传输。cleanup_completed 必须跟随真实结算；持久化与工作区释放仍需正确的后置顺序。

本轮复用了旧 V2 作为辅助证据，没有修改生产实现。挂起 Provider 对照证明：取消等待者和第二次有界清理都不会破坏原型 owner；释放门后可以结束。它不等于证明“真正永久挂起”会自动恢复。

## 10. Issue 范围与提交建议

新版标题去掉了“永久”等强修饰，突出框架主动清理期限和后续关闭行为。正文按上游 Bug 模板提供实际/预期、独立命令、输出、环境、版本与边界。

建议将 Session、共享清理器和原生客户端放在同一个调用链 Issue 中；独立客户端是解释“为什么只改 Session 不够”的辅助对照。不要把它扩大成整套 SDK 重构，也不强制维护者必须采用双层 Task。

V2 仅放在支持材料中，主复现不需要加载原型。正文明确留给维护者其他方案，例如停止等待但保留结算 handle，或更清晰的不完整清理及恢复合同。

**建议：可以在用户审阅后提交这条收窄的可靠性 Issue。** 尚未发现同类公开 Issue，也尚未看到已覆盖此取消路径的修复；但提交前必须再核对活跃分支。

## 11. 保留的限制与交付状态

仍未完成完整 SDK 回归、其他平台/Python 版本、默认传输无时序注入的生产复现、永不结束 close 的完整监督策略，以及关闭中断与迟到计量/Observer/持久化/工作区释放的全部联合边界。未评估发生频率和项目成本收益。

此前“P1”只是工程优先级判断，不是已经验证的生产事故或安全严重性。本轮的技术结论更窄，允许维护者讨论失败清理合同。

没有调用 GLM 或其他真实模型，没有修改 EDMA-5 历史数据和账本，没有改系统网络/代理，没有改 OpenCollab 核心生产代码。交付只新增本目录及证据的 Git 属性规则，并按用户授权同步到 wangzgui/OpenCollab 的现有项目分支；不提交上游 Issue 或 PR。
