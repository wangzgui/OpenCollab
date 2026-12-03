# Issue 草稿中文说明

对应正式英文稿：[issue-draft.md](issue-draft.md)。采用上游 feature_request.yml，建议标题：

> Expose per-call outcomes and RunControl for native schema-based Workflow agents

这是 enhancement，不是已证实的实现 Bug。本轮没有提交。

## 建议反馈的具体内容

Schema agent 的原生捕获与一次纠正，不能直接与 agent_run 的执行结果和 RunControl 组合。现有 Session、快照、Trace 和异常列表可以帮助重建状态；自定义捕获工具也能工作。草稿明确承认这些替代方案，请求的是更适合程序化恢复的组合接口。

## 必须一起披露的事实

三次 EDMA 缺失审计涉及无效额外字段、正常预算停止以及我们自己的恢复分流错误。纠正 Session 存在，但没有实际模型请求。历史 None 是源码推导，不是当时直接打印的返回值。

三次相同实验尝试重复五个训练作业，额外 Executor 为 8,392 Tokens，Runner 约 38 秒。不能声称这些都是框架单独造成，也不能当成尚未实施的改进节省。EDMA 应用策略仍需独立修正。

T5-r2-multi/e002 的合法 REJECT 语义误报属于另一个问题，不并入缺失审计三例。

## 审阅重点

1. 是否认可将其作为 API 可用性/组合能力需求反馈，而不使用 Bug 标题。
2. 是否认可公开上述应用侧责任与现有替代方案。
3. 是否先就 API 形态征求维护者意见，再进入范围受控的第四阶段补丁。
4. 提交时附独立复现链接与脱敏输出，并引用 PR202、236、281，避免重复已有恢复工作。

无须为这份草稿追加 API 预算。未经用户审阅，不发送 Issue、评论或 PR。
