# Selected problem

**Compose native schema capture/correction with per-call execution outcomes and RunControl.**

Classification: a public API composition/usability limitation and enhancement request. The nullable return is documented; it is not itself an implementation defect.

The strong claim “structured failures cannot be observed” is rejected. Public ctx.sessions, ctx.agent_failures, pending_cleanup_tasks, wait_for_pending_cleanup(), SDK snapshot inspection, saved traces and Workflow-wide RunResult diagnostics provide substantial information. Sequential callers can reconstruct outcomes. A custom schema-bearing Tool passed to agent_run also works and is verified.

The remaining gap is narrower: there is no supported one-call interface combining native schema validation/correction with WorkflowAgentResult and RunControl. agent(schema=...) lacks run_control and a normalized call result; agent_run has rich results but no schema parameter. Direct reuse of structured_output is rejected as a reserved tool name. The custom-tool workaround requires the caller to own capture and correction semantics.

Evidence strength: high for API shape and reproducible behavior; high for EDMA's downstream duplicate attempts; limited for the counterfactual effect of a future API. The three observed repeats have multiple causes. We do not claim a richer result alone would fix EDMA or save all failed audit tokens.

Public feedback should use the enhancement template, acknowledging existing alternatives. See issue-draft.md. No upstream issue, comment or PR has been submitted.
