# OpenCollab context and budget investigation

Investigation date 2026-12-02. Framework version 0.9.6, source commit
0d041faca476124d27f9e1d8ce9090decbfc166b. EDMA baseline
13c86ce2e75afd48af30f393a5c1c06e9e81c138.

## Historical observation

The V0.1 Single consumed 106,185 tokens. Remaining authorization was 13,815.
The next request needed 20,088 estimated input tokens before any output. Admission
correctly rejected that request. Remaining total tokens include future prompt
replays. Spending the remaining balance on another request would exceed authorization.

The saved provider ledger supplies eleven measured calls. Input grew from 5,251
to 13,180 tokens. The last successful call estimated 18,415 input tokens. Its saved
prefix contained 8,185 serialized characters of get_context results, 12,558 of
assistant messages, 4,888 of evidence results, 4,001 of execution tool results,
2,825 of plan acknowledgements, 5,752 of system messages and 8,130 of user input.
Characters and measured provider tokens are different quantities. Native request
annotations and current tool schemas prevent exact reconstruction from the final
snapshot alone. See verification/v02/historical-context.json for each call.

## Source chain

* edma.workflow.run_with_opencollab invokes OpenCollab.workflow with an explicit
  transport and budget. Framework session usage remains authoritative.
* opencollab/bootstrap/authored_workflow_bridge.py owns authored Workflow child
  calls and budget linkage. opencollab/application/session_run.py owns Session
  completion and stopping.
* opencollab/application/_session_run_completion.py,
  _request_budget_requirements asks RequestTokenEstimatorPort for the outbound
  estimate. _request_output_limit compares reserved input plus minimum output
  against remaining_budget_tokens and raises _TokenBudgetStop on insufficient
  room. Session and hard RunControl ceilings both apply.
* opencollab/adapters/llm/client.py, estimate_request_tokens normalizes provider
  requests. opencollab/domain/token_estimation.py includes message envelopes,
  tool definitions and protocol framing.
* opencollab/application/run_control.py exposes BudgetSnapshot, BudgetDecision
  and RunControl. Decisions can change a soft ceiling within the hard limit.
  history_trigger_tokens is the public context-management configuration used here.
* opencollab/bootstrap/container.py, _history_compaction_settings resolves history
  trigger and target from model context_window. An explicit RunControl threshold
  lowers the trigger and sets target to 75 percent of that trigger.
* opencollab/application/shaping/pipeline.py and compaction_summary.py perform
  history shaping and summaries. They preserve framework history policies.
* Native structured output adds capture/schema validation and may request a
  correction. Its input and output still consume the same session/workflow budget.

## Attribution and implemented strategy

The historical rejection follows the intended hard-budget rule. Evidence supports
EDMA prompt/result duplication, repeated template code generation and inadequate
completion reservation. A context-window threshold can fire later than an
application's economical threshold, because context capacity and cumulative
authorization are distinct constraints. The public RunControl threshold provides
an existing extension point.

V0.2 uses that extension, compact external memory, declarative standard execution,
bounded evidence-only correction, pre-training audit reservation and deterministic
final evaluation after LLM token exhaustion. Native and application reservations
continue to reject unaffordable calls. Native compaction events and request source
sizes are recorded. Information retention and real-model utility still require
their planned behavioral evaluation.

The application explicitly labels Single-Persistent and Single-Compressed.
Neither variant introduces additional scientific roles. Executor chooses and
diagnoses implementations, proposes bounded transformations and can submit custom
source. Standard pipeline assembly belongs to the trusted worker contract.

## Issue search and current disposition

GitHub connector searches in RISE-X-Lab/OpenCollab for is:issue compaction budget
and is:issue history_trigger_tokens returned no results on 2026-12-02.
These queries are limited keyword searches. Repository CONTRIBUTING.md was read.
No implementation defect is established by the historical budget stop, so no
upstream issue or PR has been drafted or submitted. The V0.2 strategy is an EDMA
application improvement using public SDK controls. Further evidence could justify
a separate, narrowly scoped framework report.

## V0.2 behavioral verification

The reserved smoke completed two accepted experiments in one compressed scientific
session (91,243 tokens). The r3 competition Single completed three accepted
experiments (94,395 tokens). Its native workflow records one session. Native
context_shaping events retain before/after token estimates and the applied rung;
provider ledgers retain measured input tokens and source character sizes.

The r2 Single instead stopped after a valid reference with a free-text progress
summary. This is allowed by agent_run's plain-text completion contract, and was
addressed by EDMA's public BudgetDecision.final_prompt continuation strategy.
The same release fixes advertised task/profile reads that EDMA wrongly denied.
The r3 Multi still generated invalid optional custom source and repeated rejected
configurations. These are retained protocol/planning failures, with deterministic
rejection before training, not evidence of a framework defect.

V0.1 to V0.2 changes combine templates, memory, budget, model families and prompts.
They do not isolate the effect of native compression. No compaction superiority
or framework bug is inferred from the successful r3 Single run.
