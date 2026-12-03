# Source and public API analysis

Version: OpenCollab 0.9.6 at 0d041faca476124d27f9e1d8ce9090decbfc166b. Current upstream main was independently verified equal to this SHA. This is one source version, not two independent test populations. source-map.json gives exact AST function/class ranges, file digests and immutable upstream URLs for 20 relevant modules.

## Call chain

WorkflowContext.agent (application/workflow.py) validates names/timeouts, acquires a shared budget lease and concurrency permit, then calls WorkflowStructuredMixin._run_structured_agent. StructuredOutputTool validates the schema before session creation. The runtime factory builds an actual Session with the capture tool. _run_session_turn adds a user message and runs the Session through the shared deadline and cancellation ownership.

A valid captured payload returns the dict. Ordinary prose is not a valid capture. Missing capture can create _forced_structured_commit: same capture object, copied exploration, capture-only tool and remaining deadline/lease. The second session does not receive a new independent budget. Both Session usages belong to the workflow.

Build/run exceptions produce safe agent_failures records. Timeout, ordinary missing capture and budget stopping can return None without exception records. Invalid schema definitions raise ValueError before the catch block. Shared budget admission may raise WorkflowBudgetExceeded before a Session exists. External cancellation propagates. Therefore “every failure returns None” is also false.

## Results and existing observations

| Capability | agent(schema=...) | agent_run |
|---|---|---|
| Native validated dict + correction | yes | no schema parameter |
| Returned status/reason/session/steps/budget/cleanup | nullable payload only | WorkflowAgentResult |
| RunControl budget decision + on_event | not a parameter | supported |
| Fine-grained step/system prompt/cleanup options | workflow-level defaults, per-call budget/timeout | explicit per-call controls |
| Exceptions and workflow diagnostics | public agent_failures, final RunResult | same plus call result |
| Pending cleanup | owned publicly; wait_for_pending_cleanup | bounded settlement and call flags |

ctx.sessions is a public read-only view; underlying Session state distinguishes budget, overflow and normal completion in sequential probes. SDK OpenCollab.read_session_snapshot reads both snapshot and journal. Logs/traces are useful and not alleged missing. The exception list is documented for exceptions, not every ordinary stop. Aggregate Workflow completed means the parent function completed; it is not a guarantee of every child's structured success.

A captured answer normally stops the raw Session with “interrupted by user” because the capture cancellation event fires. A future logical structured result must recognize successful capture rather than blindly copying this raw terminal reason. The timeout probe returns with pending cleanup, then the public cleanup wait drains it and releases the lease. No leak is established.

## Historical recovery boundary

edma.workflow awaits ctx.agent and passes the result to Controller.audit. verify_audit supplies “Auditor did not submit a valid assessment” for missing/invalid assessment. The evidence-only repair predicate requires isinstance(payload, dict); a None result therefore falls through to code repair, clears last_validation and increments attempt. This is EDMA policy. The framework neither requests nor requires retraining.

Three first audit sequences contain an invalid extra field, no accepted structured capture, budget-stopped exploration and a correction Session with zero provider calls. The pinned return branches imply None. The historical Python return itself was not instrumented, so the evidence labels this as source-derived, not a directly logged return value.

## P1 / P2 findings

ContextPressure calibrates estimates from measured usage. ShaperPipeline and reactive layers retain protocol groups and pinned sources; the default eager output clearing layer is omitted. Native context checks are not all length-changing compressions. RunControl.history_trigger_tokens is an existing application control, and final_prompt supplies live state. No trace proves critical EDMA constraints were lost because of compaction.

ToolFactsCollector supports observed execution, writes/content changes and submissions. ToolRuntime supplies observations; _LoopBatch.finish explicitly handles custom reported content changes. loop_workspace_observer is an existing duck-typed observer hook. These mechanisms must be evaluated before proposing a new state-dependency API. Current EDMA loop stops do not establish a false positive.

## Design for a later stage (not implemented)

Offer an opt-in structured call result, possibly a separate WorkflowStructuredResult or schema support on agent_run. Preserve legacy agent(schema) behavior. Expose value, stable logical reason code, capture validity, attempt/session references, total usage, actual grants and cleanup/workspace readiness. Support RunControl through both exploration and correction.

Reuse current ownership, sanitized diagnostics and the shared lease/deadline. Do not duplicate charges for copied history, grant a fresh budget per attempt, swallow CancelledError, treat capture cancellation as failure, or return a fabricated payload. Cleanup-complete must include late provider usage and persistence. Raw transcripts should remain referenced rather than embedded in the result.

Stage-four controls should isolate this API/policy from model changes: deterministic failure scenarios, concurrent calls with repeated labels, unknown/late usage, cancellation, filtering, correction exhaustion and successful capture before terminal cleanup. Compare a caller's recovery routing and redundant training count with identical scripted responses. EDMA audit-only recovery must be changed separately and explicitly. No performance improvement is claimed yet.
