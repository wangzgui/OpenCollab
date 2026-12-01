# 证据驱动的多智能体实验系统

项目位于 OpenCollab fork 的 `examples/evidence-driven-experiments/`。
框架核心固定于 `0d041faca476124d27f9e1d8ce9090decbfc166b`，没有修改。

## 本轮交付范围

实现完整的受控连续实验流程：数据理解与 EDA → 假设与实验卡 → 代码提交 →
受限执行 → 确定性验证 → 审计 → 有限修复 → 历史分析 → 下一轮 → 最终报告。
默认最多 3 个实验，每个实验最多修复 1 次；数量、失败、Token、费用、时间和计算资源都有约束。

**按用户要求，暂不配置、不接入模型 API。** 离线验收使用测试目录里的脚本化响应，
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
用户确认服务商、模型与预算之后，才接入真实模型传输层。

## 数据与适用范围

支持不同 CSV 分类和回归任务，数值/类别特征、缺失值和可选无标签测试集。
支持准确率、平衡准确率、加权 F1、二分类 ROC AUC、RMSE、MAE、R²。
实验卡明确声明均值/中位数填补、是否标准化和一阶/二阶数值特征变换；运行时逐项核对，
并采用固定的类别缺失填补与独热编码协议。二阶展开限制为最多 40 个已选特征。
采用固定随机划分，分类任务分层；暂不支持时间或分组划分、多模态、大规模搜索。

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

## 结果与后续工作

每次运行保留实验卡、来源、依赖关系、代码、模型、预测、原始日志、审计、修复、选择依据、
框架 Trace、资源统计及 Markdown/JSON 报告。`private-data/` 保存复现所需私有数据，不能公开上传。
宿主不加载候选模型 pickle/joblib；复现应在容器中重新运行冻结代码。

尚未验证真实模型效果，尚未完成五任务重复对照或消融，也没有为了凑数创建 Issue。
自动崩溃恢复暂未实现；已有归档可核验和分析。
本轮实际验证记录见 [verification/README.md](verification/README.md)。
