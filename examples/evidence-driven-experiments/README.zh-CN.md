# 证据驱动的多智能体实验系统

第三章最终交付：[DELIVERY.md](DELIVERY.md)

研究证据入口：[DELIVERY.md](DELIVERY.md)，串联系统实现、原始 EDMA-5 评测、
C1 Issue 与候选补丁、Auditor 消融及其既有 `verification/` 档案。
课程链接清单与综合 PDF 单独交付，不放入项目仓库。

独立 Auditor 角色消融实验：[协议、证据与结果入口](verification/auditor-ablation-20261204/README.md)。
这组新的 Full/No-Audit 实验与历史 Single/Multi EDMA-5 评测分开归档。

信息生命周期：[调查报告](verification/information-lifecycle-20261204/report.zh-CN.md)、
[信息流图源](verification/information-lifecycle-20261204/information-flow.mmd)、
[源码索引](verification/information-lifecycle-20261204/source-index.json)及
[轨迹证据](verification/information-lifecycle-20261204/trace-facts.json)。

项目位于 OpenCollab fork 的 `examples/evidence-driven-experiments/`。
历史 EDMA 科学实验的框架核心固定于 `0d041faca476124d27f9e1d8ce9090decbfc166b`，没有修改。
当前项目分支另包含之后独立验证的 C1 生命周期补丁；它没有用于此前冻结的科学实验。

## 第三章最终交付

见[最终中文报告](FINAL-PROJECT-REPORT.zh-CN.md)、[英文摘要](FINAL-PROJECT-REPORT.md)、
[C1 最终复核](verification/final-closure-20261204/README.md)及
[Issue 最终稿](verification/final-closure-20261204/issue-final.md)。
原始评测与[事后基础设施补偿](verification/edma5-infrastructure-replacement.zh-CN.md)分开保留，
不覆盖原始 30 次和全部 36 条运维记录。
经审批与最后去重，已提交 [C1 Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)，课程所需链接已补齐。
提交后回读评论数为 0，等待维护者反馈；没有创建 PR。
生产候选通过定点验证，过去完整回归的失败与超时仍未全部排清，不能据此声称已满足合并标准。
最终报告和 DELIVERY.md 现已整合信息生命周期调查及独立 Auditor 消融进阶挑战，
保留失败运行和语义复核覆盖不足的限制；没有开展 A/B/C 信息策略对照实验。

## V0.2 开发

EDMA-5 已完成：30 次真实 GLM-4.6V 运行、27 次交付、73 个有效实验，27/27 个有效最终方案通过独立训练指标复现。
三次连接失败均保留，没有重跑。见[中文正式报告](verification/edma5-evaluation.zh-CN.md)、
[冻结协议](docs/edma5-experimental-protocol.md)及[执行命令](docs/edma5-usage.md)。
Single 的任务级 Holdout 均值更好，Multi 使用更少 Token；小样本结果不证明一般性优劣。

新增声明式执行、证据修复、原生上下文控制、CPU boosting、训练折内拟合的特征操作、
分组/时间/交叉验证及 Final Refit。详见 [架构与配置](docs/v02-architecture.md)、
[变更记录](CHANGELOG.md) 和 [框架调查](docs/v02-framework-investigation.md)。
下述 V0.1 实验记录继续保持历史含义。
V0.2 的真实运行、保留的失败、回归测试与资源核算见
[中文优化报告](verification/v02-analysis.zh-CN.md)。

## 本轮交付范围

实现完整的受控连续实验流程：数据理解与 EDA → 假设与实验卡 → 代码提交 →
受限执行 → 确定性验证 → 审计 → 有限修复 → 历史分析 → 下一轮 → 最终报告。
默认最多 3 个实验，每个实验最多修复 1 次；数量、失败、Token、费用、时间和计算资源都有约束。

**V0.1 已通过智谱真实文本、工具和结构化输出测试，以及包含独立证据审计的完整真实模型 Docker Smoke。**
Pilot 的实际结果与限制见 [V0.1 记录](verification/v01-status.md)。
真实 S4E2 Pilot 已完成：Multi 完成三个有效实验，Holdout 准确率 88.7283%，提交文件
通过本地验收；Single 在完成验收前失败。两组结果及失败原样保留，详见
[中文实验报告](verification/v01-analysis.zh-CN.md)。仅一个任务、每组一次，不代表普遍优势。
首轮离线验收使用测试目录里的脚本化响应，
但执行的是实际 OpenCollab Workflow、Session 和真实 Docker/scikit-learn 作业。
这些验收证明软件链路可运行，不证明 LLM 规划或审计质量，也不证明多智能体优于单智能体。

## 两种模式

- Multi：Planner、Executor、Auditor 使用独立会话，Controller 负责交接。
- Single：一个持续会话负责规划、执行和自审，作为后续实验基线。
- 两者共用工具能力、数据划分、验证器、资源约束和归档格式。

## 环境与命令

需要 Linux 或 WSL2 Linux、Python 3.11 和运行中的 Linux Docker Engine。
原生 Windows Python 不作为 OpenCollab 执行环境。安装、建镜像和测试的完整命令见
[英文 README](README.md)。

在已安装依赖、构建镜像后：

```bash
python -m edma.cli doctor
python -m edma.cli make-fixtures /tmp/edma-fixtures
python -m edma.cli profile /tmp/edma-fixtures/synthetic.json --output /tmp/edma-profile
EDMA_DOCKER_TESTS=1 pytest tests -q
python tests/run_offline_acceptance.py /tmp/edma-fixtures/synthetic.json \
  --mode multi --output /tmp/edma-acceptance-multi
```

`--mode single` 可检验单会话模式。测试目录中的验收入口不是生产模型替代品。
`python -m edma.cli reproduce 已有运行目录 --output 新目录` 会在记录的镜像中重新执行选中代码，
核对私有数据、可信 Worker 和预测指标；不调用模型。
生产命令为 `api-probe`、`run`、`freeze-pilot`、`compare-pilot`，详见
[V0.1 接入与实验协议](docs/pilot-v01.md)。统一使用官方 GLM-4.5-Air，关闭思考模式，
无自动重试和模型切换；密钥只从本地环境变量读取。资源包与现金扣费保护无法确认时不发请求。
经用户逐次追加，累计 Smoke/连通性预算 120K、Pilot 预算 240K（每组 120K），
总授权 360K；历史消耗保留，未知用量会阻止后续调用。

## 数据与适用范围

支持不同 CSV 分类和回归任务，数值/类别特征、缺失值和可选无标签测试集。
支持准确率、平衡准确率、加权 F1、二分类 ROC AUC、RMSE、MAE、R²。
实验卡明确声明均值/中位数填补、是否标准化和一阶/二阶数值特征变换；运行时逐项核对，
并采用固定的类别缺失填补与独热编码协议。二阶展开限制为最多 40 个已选特征。
支持固定随机/分层划分、Group Split、Time Split、K-Fold 与 Stratified K-Fold。
分组与时间协议须指定 split_column。多模态与大规模搜索仍在能力范围之外。

可通过通用 `id_column` 保留原始 ID 并排除其训练特征身份，使用 `sample_submission`
验证列名与 ID 顺序，恢复类别标签；也支持显式映射的概率提交。外部预测或提交验收失败时，
完整任务成功状态为 false，内部实验结果仍单独保留。比赛配置只在 `tasks/` 示例中。

数据画像包含缺失、IQR 异常、重复、分布、特征相关与目标关联、训练/验证及外部测试分布差异、
启发式泄漏提示。最终留出集不进入自适应规划。相同特征行跨划分会提示语义审查；
重复特征本身不是泄漏的充分证据，重复实体可能需要后续分组划分支持。

## 可信边界

Executor 不获得宿主 Shell。容器输入只读、输出隔离，网络关闭，非 root，移除 capabilities，
启用 no-new-privileges，并限制 CPU、内存、进程数、时间与输出大小。
候选容器不含 API 凭据、私有评价标签或 Controller 验收代码。

验证器重算指标、检查样本对齐、划分、代码和配置身份、产物完整性及流水线构建约束。
Auditor 不读取 Executor 自我评价；PASS 必须有当前证据引用，并实际读取执行及 Runner 记录。
LLM 无权覆盖失败的确定性检查。静态检查仍不能证明任意 Python 不存在所有泄漏路径。

## 结果与交付限制

每次运行保留实验卡、来源、依赖关系、代码、模型、预测、原始日志、审计、修复、选择依据、
框架 Trace、资源统计及 Markdown/JSON 报告。`private-data/` 保存复现所需私有数据，不能公开上传。
宿主不加载候选模型 pickle/joblib；复现应在容器中重新运行冻结代码。

真实模型 Smoke 和五任务 Single/Multi 重复对照均已完成。
C1 已提交为[上游 Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)，等待维护者反馈。
生产候选通过了 122 项专项及相关测试和原生关闭定点对照；[交付导航](DELIVERY.md)提供
63 次观察及单独的四节点补充复核。历史全量回归仍有失败和超时，不能声称全量绿色或达到 PR 合并标准。
没有创建 PR，也不声称获得上游认可。历史主对照不能隔离单个机制的因果贡献。
独立的 [Auditor 消融](verification/auditor-ablation-20261204/README.md)现已完成 30 次新的 Full/No-Audit 运行，
比较完整审计策略的处理效应，保留失败与语义复核覆盖不足的限制。
自动崩溃恢复暂未实现；已有归档可核验和分析。
本轮实际验证记录见 [verification/README.md](verification/README.md)。
