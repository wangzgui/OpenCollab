# EDMA Stage 3: OpenCollab framework investigation

Investigation date: 2026-12-03. Application baseline: 875a67e72da85abe2071382c027ad10bcf2a8ea3. Core: OpenCollab 0.9.6, 0d041faca476124d27f9e1d8ce9090decbfc166b. The checked upstream main is the same SHA, not a second independent implementation. [Chinese report](framework-investigation.zh-CN.md).

## Finding and scope

Select an **API composition enhancement**: make native schema capture/correction available together with per-call execution outcomes and RunControl. This is not a demonstrated implementation bug. The documented nullable return works as specified.

The stronger hypothesis that structured failures are unobservable is rejected. Public Session inspection, exception records, snapshots/journals, cleanup ownership and traces already provide meaningful diagnostics. The narrower problem is that callers cannot directly compose the framework's native structured policy with its richer managed-call API.

No framework patch, EDMA science change, live model request, upstream issue/comment/PR or new EDMA-5 run was made. Original results remain historical evidence. [Evidence directory and commands](framework-investigation/README.md), [English issue draft](framework-investigation/issue-draft.md), [Chinese draft explanation](framework-investigation/issue-draft.zh-CN.md).

## Historical review and candidate screening

The review covers MVP tests, V0.1 smoke/Pilot, V0.2 contracts/context/recovery workarounds, GLM-4.6V compatibility, 30 formal runs and compensation. [Candidate register](framework-investigation/candidate-issues.md) separates 17 observations; [stage index](framework-investigation/historical-stage-index.json) links the original records. Four audit/retraining cases received session-by-session inspection.

| Candidate | Reality / core relation | Independent reproduction | Impact / generality | Duplication / risk | Decision |
|---|---|---|---|---|---|
| Native schema + managed-call composition | Real EDMA interface choice; signatures verify missing combination | 17 SDK scenarios and public alternatives | Recovery integration applies to schema-based workflows generally | Related PR202/236 and active PR281; cancellation, budget and compatibility require care | Select enhancement |
| Missing audit routed to code repair | Direct EDMA source and repeated inputs | Historical forensic reader | Three extra experiment attempts | Application-owned policy | Document separately |
| Context shaping loses constraints | Real shaping cost, but no verified lost constraint | No isolated failing example established | Organization-level token difference is confounded | Existing controls and merged fixes | Do not report as defect |
| Custom-tool false loop block | Real loop stops, but invalid repeated operations | No useful invocation shown falsely blocked | ToolFacts already has custom progress hooks | Safety regression risk if weakened | Reject current allegation |
| Budget stop below total cap | Actual input reserve exceeded remaining budget | Source and recorded request estimates | Correct authorization protection | No new budget granted by correction | Negative finding |
| Provider / launch / flaky upstream test | Real failures, mixed environment/application causes | Transport not rerun; historical test passes independently | Not evidence of core defect | Preserve original failures | Exclude from selected issue |

## Source chain and API boundary

Exact definitions, ranges, digests and immutable upstream links for 20 files are in [source-map.json](framework-investigation/source-map.json). [Detailed analysis](framework-investigation/source-analysis.md) covers context, budgets and ToolFacts.

| Source at the pinned core | Relevant definition |
|---|---|
| opencollab/application/workflow.py:520 | WorkflowContext.agent; lease/permit, schema dispatch and finally cleanup ownership |
| opencollab/application/workflow_structured.py:70,176 | _run_structured_agent, _forced_structured_commit |
| opencollab/application/structured_output.py | Schema validation/capture and cancellation callback |
| opencollab/application/workflow_agent_run.py:18,55 | WorkflowAgentResult and agent_run |
| opencollab/application/workflow_budget.py:150 | _capped_session_budget; shared call lease |
| opencollab/application/run_control.py:23,36,51 | BudgetSnapshot, BudgetDecision, RunControl |
| opencollab/bootstrap/_workflow_runtime_session.py | Session construction and runtime wiring |

agent(schema) installs StructuredOutputTool, runs exploration, and checks a validated capture. Missing capture can trigger a capture-only Session carrying exploration and sharing the remaining lease/deadline. It does not grant a new budget. Schema-invalid definition errors can raise before Session construction; external cancellation propagates. Ordinary no-capture, budget stopping, timeout and some overflow paths return None. Exceptions may populate agent_failures; it is not documented as an exhaustive registry of all stops.

agent_run exposes status/reason/usage/session/grants/cleanup readiness and accepts RunControl, but has no schema argument. agent(schema) has no RunControl argument or rich call return. This is the selected composition gap.

Existing alternatives are substantial: ctx.sessions, ctx.agent_failures, pending_cleanup_tasks, wait_for_pending_cleanup(), OpenCollab.read_session_snapshot() and final Workflow RunResult. The native reader must replay journals; inspecting only the base JSON can miss terminal state. A custom schema-bearing capture tool with agent_run also works; native correction policy then belongs to the caller. Reusing the reserved structured_output tool name is rejected.

A successful capture stops its raw Session with “interrupted by user.” A future logical result must normalize this as successful capture, rather than blindly treating the raw stop as failure.

## What happened in the three audit cases

[Historical index](framework-investigation/historical-evidence-index.json) and [raw per-case analysis](framework-investigation/raw-results/historical-final) retain terminal snapshots, tool errors, call windows, validation records and per-fold input comparisons.

All three first audits sent the extra required_pass_citations property, which the strict schema correctly rejected. Exploration then could not admit another input. The native correction Session existed, but **made zero model requests**, because its copied input was larger still.

| Run / experiment | Exploration reserve / remaining | Correction reserve / remaining | First audit calls / reported tokens |
|---|---|---|---|
| T3-r2-multi/e001 | 9,768 / 7,378 | 13,911 / 7,378 | 5 / 24,622 |
| T2-r2-multi/e001 | 10,398 / 10,266 | 15,019 / 10,266 | 4 / 21,734 |
| T5-r3-multi/e001 | 9,776 / 8,325 | 13,823 / 8,325 | 5 / 23,675 |

No valid capture was accepted. The historical Python return was not directly logged: None is a source-derived inference from those traces, terminal snapshots and pinned return branches, not a direct observation.

edma.application.Controller.audit at line 590 receives the missing assessment. Its evidence-only repair condition around line 635 requires a dictionary. None therefore falls through to code repair, clears last_validation and repeats execution. This is **EDMA recovery policy**, not an instruction from OpenCollab.

The three unchanged experiment attempts comprise five training jobs, since T2 repeats all three CV folds. Observed extra Executor cost is three calls / **8,392 tokens**. Duplicate runner time totals **37.9995 seconds**, including only **0.3263 seconds** of pipeline.fit. Inputs match per corresponding fold; validation passed before and after. These are downstream observed costs, **not measured savings** attributable to the proposed API.

The failed first audits consumed 70,031 tokens collectively; this is context, not a claim that all 70,031 tokens were caused by, or recoverable through, the API gap.

T5-r2-multi/e002 is different: a valid REJECT was captured, based on a semantic false alarm concerning already-generated quadratic features. It adds one repeat, but is excluded from the three missing-assessment costs. Richer execution outcomes alone do not cure scientific reasoning errors.

## Offline reproduction and counterevidence

[Standalone probe](framework-investigation/reproductions/structured_call_probe.py) runs real SDK Session, schema, correction, admission, cancellation and cleanup paths. It injects deterministic in-process Provider responses; it does not stub an internal function to return None. No data, Docker, external model or credential is needed. Returned Usage(10,3) values are **simulated**, never added to the study ledger.

The 17 scenarios cover capture, successful correction, invalid schema output, prose without capture, correction exhaustion, timeout, overflow, provider error, pre-call budget stop, schema-definition/build errors, caller cancellation, rich agent_run outcomes, a working custom capture alternative and reserved-name rejection. [Compact results](framework-investigation/probe-summary.json), [final raw results](framework-investigation/raw-results/final-probe-002/results.json).

Sequential public Session inspection distinguishes several identical None/empty-exception outcomes. The parent Workflow completing is not equivalent to its child having a valid structured result. Timeout cleanup is publicly owned and drains after the explicit wait; no leak is established. Cancellation propagation is deliberately caught by the probe's parent only to record it.

| Check | Actual result |
|---|---|
| New real-SDK investigation tests | 18 passed, zero skipped |
| Relevant upstream schema / control / shaping / loop tests | 212 passed, 2 failed at setup due missing Linux git |
| Historical snapshot test independent rerun | 1 passed |
| New reproduction/test Python lint | Passed after wrapping one overlong diagnostic string |

The two Git failures are environment limitations, not passing checks and not framework defects. Original failure XML is retained. This targeted investigation is not a rerun of the entire frozen application release suite. [Test records](framework-investigation/test-results.json).

## Upstream search

[Search report](framework-investigation/upstream-search.md) and [retained results](framework-investigation/upstream-search-results.json) cover current visible issues and all-state keyword PR searches, contribution guidance and feature template. No exact visible issue was found for the chosen composition request. This is bounded search evidence, not proof no historical discussion ever existed.

Merged PR201/202/212/236/159/149 provide relevant existing capabilities. Active [PR281](https://github.com/RISE-X-Lab/OpenCollab/pull/281) contains related recovery/budget work; its inspected head f439c26c4de5f419f063dd06d6c0a30a8f9252eb retains the API split. The draft should acknowledge that work, rather than duplicate its runtime fixes.

## Proposed next-stage validation

Offer a backward-compatible opt-in structured outcome or schema support on agent_run, preserving legacy agent(schema) semantics. Reuse native capture/correction and shared lease/deadline; expose validated value, stable logical reason, attempt/session references, usage/grants, safe diagnostics and cleanup readiness. Support RunControl across attempts.

Costs include additional public API commitments, concurrent correlation and lifecycle complexity. Never double-count copied history, reset budgets, swallow cancellation or publish late usage as settled. Keep transcript references instead of embedding sensitive messages.

Stage four should compare the original and proposed interface with identical deterministic responses and budgets. Separately test EDMA audit-only routing using frozen validated artifacts. Cover capture cancellation, correction exhaustion, timeout, filtering, build errors, late usage and concurrent same-label calls. Measure routing decisions, extra requests, training jobs and cleanup/accounting correctness. No improvement result is claimed before that implementation and experiment.

## Preservation and remaining limits

No newly charged tokens: cumulative study accounting remains **3,028,005**, including **33,880** historical unknown reservations. The protected ledger digest is retained in [resource-preservation.json](framework-investigation/resource-preservation.json). No credentials or raw datasets are included.

Evidence is strong for signatures, deterministic behavior and observed redundant work, but limited for hypothetical savings and broader prevalence. The current stage is complete as an investigation and issue draft; upstream publication and framework implementation await user review.
