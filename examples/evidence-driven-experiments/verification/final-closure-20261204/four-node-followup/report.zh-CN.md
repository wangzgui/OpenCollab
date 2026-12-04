# 指定四节点 Before/After 补充复核

日期：2026-12-04（北京时间）。起点 `7a89c34a`，已切回 `feat/evidence-driven-experiments` 并快进到该版本，工作区起始干净。
仅补齐用户指定的四个节点，不修改生产源码或测试断言，不重跑 63 次关闭观察、122 项专项或完整 pytest。

## 结论

| 节点 | Before | After | 判断 |
|---|---|---|---|
| False-source | PASS，1/1 | PASS，1/1 | 原版和补丁版都通过 |
| True-branch | PASS，1/1 | PASS，1/1 | 原版和补丁版都通过 |
| True-source | PASS，1/1 | PASS，1/1 | 原版和补丁版都通过 |
| rebase-local | PASS，1/1 | PASS，1/1 | 原版和补丁版都通过 |

八次执行均真实完成，exit=0，每份 JUnit 恰好一个通过用例、无失败/错误/跳过。总耗时 **108.926 秒**。
**本轮未复现出这四个节点的补丁回归**，没有修改 C1 或测试，没有追加重复。
一次配对通过不证明不存在低概率时序问题，也不能抹去旧的失败、超时或代替全量绿色回归。

## 版本、环境与独立执行

- Before：`0d041faca476124d27f9e1d8ce9090decbfc166b`。
- After：`c2be613124529c093b9693e1b63e53c387c8a3a9`。
- 使用此前可靠的隔离 Linux Git checkout，每次调用先核对 HEAD 和 opencollab/tests 无跟踪修改；两个测试文件 SHA-256 一致。
- 同一 Python 3.11.14、pytest 9.0.3、openai 2.36.0、httpx 0.28.1、WSL2 Linux / glibc 2.27。
- 两组使用完全相同的 venv、PATH、Git 运行目录与动态库配置，子进程能找到同一 Python 和 Git；无依赖安装或系统设置修改。
- 每节点/版本一个全新 pytest 进程，串行交错 Before/After，避免本轮并行负载；测试临时工作区互相独立。
- 预设每调用 60 秒，超时后最多 10 秒中断宽限及 5 秒强制终止宽限；总准入上限 600 秒。
- 预设仅在两组结果不同时追加两轮配对，最多每节点/版本三次；此次结果一致，全部只运行一次。
- 复用 source-checked 离线启动器，主测试进程拒绝非回环连接并清除模型凭据；测试使用现有 Fake/脚本化模型，无真实付费请求。

完整节点 ID、环境、依赖和测试哈希见 [manifest](raw-results/manifest.json)；执行顺序、真实命令和耗时见 [results](raw-results/results.json)。
三个 snapshot 测试实际执行 Session 及 authored workflow 子进程生命周期；rebase-local 使用本地 Git/Worktree，无真实 Docker 需求。
stdout 中有实际导入源码路径断言。没有 Mock 待核查结果，也没有改变原测试时限或断言。

## 历史证据与归因边界

先检查了 [历史原版控制 JUnit](../../c1-fix-20261203/raw-results/development-baseline/results.xml)：
True-branch、True-source 确有原版通过；False-source、rebase-local 不在那份 14 节点控制中，不能填成通过。
精确映射见 [historical-evidence.json](historical-evidence.json)。本轮新配对用于相同环境下直接比较，不重跑那一批历史控制。

历史补丁版大范围执行有这些节点的失败记录，其证据与此前全量超时都原样保留。
本轮八次隔离执行均通过，故没有得到“Before 通过、After 稳定失败”的回归复现；也没有证据把旧失败确定归因于 C1。
负载、进程启动和时序可能是影响因素，但本轮未做单因素研究，**不将这些可能性写成已证实根因**。
不宣布此前完整回归转绿，不新增问题、修复或 PR，也不使用这些结果证明上游认可。

## 每次原始证据

| 节点 | 版本 | 退出码 | 耗时秒 | 原始文件 |
|---|---|---:|---:|---|
| False-source | before | 0 | 17.429 | [stdout](raw-results/False-source-before-r1/stdout.log) / [stderr](raw-results/False-source-before-r1/stderr.log) / [JUnit](raw-results/False-source-before-r1/results.xml) / [退出码/命令](raw-results/False-source-before-r1/result.json) |
| False-source | after | 0 | 16.809 | [stdout](raw-results/False-source-after-r1/stdout.log) / [stderr](raw-results/False-source-after-r1/stderr.log) / [JUnit](raw-results/False-source-after-r1/results.xml) / [退出码/命令](raw-results/False-source-after-r1/result.json) |
| True-branch | after | 0 | 16.911 | [stdout](raw-results/True-branch-after-r1/stdout.log) / [stderr](raw-results/True-branch-after-r1/stderr.log) / [JUnit](raw-results/True-branch-after-r1/results.xml) / [退出码/命令](raw-results/True-branch-after-r1/result.json) |
| True-branch | before | 0 | 16.107 | [stdout](raw-results/True-branch-before-r1/stdout.log) / [stderr](raw-results/True-branch-before-r1/stderr.log) / [JUnit](raw-results/True-branch-before-r1/results.xml) / [退出码/命令](raw-results/True-branch-before-r1/result.json) |
| True-source | before | 0 | 15.562 | [stdout](raw-results/True-source-before-r1/stdout.log) / [stderr](raw-results/True-source-before-r1/stderr.log) / [JUnit](raw-results/True-source-before-r1/results.xml) / [退出码/命令](raw-results/True-source-before-r1/result.json) |
| True-source | after | 0 | 15.806 | [stdout](raw-results/True-source-after-r1/stdout.log) / [stderr](raw-results/True-source-after-r1/stderr.log) / [JUnit](raw-results/True-source-after-r1/results.xml) / [退出码/命令](raw-results/True-source-after-r1/result.json) |
| rebase-local | after | 0 | 4.758 | [stdout](raw-results/rebase-local-after-r1/stdout.log) / [stderr](raw-results/rebase-local-after-r1/stderr.log) / [JUnit](raw-results/rebase-local-after-r1/results.xml) / [退出码/命令](raw-results/rebase-local-after-r1/result.json) |
| rebase-local | before | 0 | 5.063 | [stdout](raw-results/rebase-local-before-r1/stdout.log) / [stderr](raw-results/rebase-local-before-r1/stderr.log) / [JUnit](raw-results/rebase-local-before-r1/results.xml) / [退出码/命令](raw-results/rebase-local-before-r1/result.json) |

stderr 为空也保留空文件；没有缺失 JUnit，也没有把未执行记作通过。没有失败结果需要过滤。
36 个原始文件的字节数与 SHA-256 见 [原始证据索引](raw-evidence-index.json)。

## 复现方式

在同一 POSIX 开发环境准备上述两个干净 Git checkout，共用一个已安装依赖的 venv，
将该 venv 的 bin、近期版本 Git 和所需工具加入同一个 PATH 后，执行：

```bash
python run_followup.py --before /path/to/main-0d041fac --after /path/to/c2be6131 --output /tmp/new-four-node-run
```

输出目录必须不存在，防止覆盖。执行器会验证提交和测试文件身份；具体命令在每次 result.json 中留档。
本轮实际运行的原始调度脚本另存 [run_followup.executed.py.txt](raw-results/run_followup.executed.py.txt)，
发布脚本仅折行两处长行以满足 Ruff，未改变控制策略或测试内容。
这是一份已经完成的证据记录，不要求交付时再次运行。

## 最终交付判断

四节点疑点已获得实际配对证据，可以与 [DELIVERY.md](../../../DELIVERY.md)、原实验、Issue #285 和生产改进一起提交导师。
Issue 等待维护者反馈，完整仓库回归仍未全绿，没有 PR 或合并，也没有上游认可。
本轮仅更新导航、README 和验证证据，完成后停止。
