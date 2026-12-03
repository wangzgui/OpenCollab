# Candidate screening and negative findings

Classification is evidence-based. Only C1 is selected, as an API enhancement/design limitation, not a proven implementation bug. No framework patch is implemented.

| ID | First stage / evidence | Attribution and mitigation | Framework relation / disposition |
|---|---|---|---|
| C1 | V0.2 interface choice; T3-r2-multi/e001, T2-r2-multi/e001, T5-r3-multi/e001 | Native capture lacks the per-call outcome/RunControl composition available to agent_run. Manual Session inspection works. | Select narrow API composition gap; independently reproduced. |
| C2 | Same three formal attempts | None bypasses EDMA evidence-repair predicate (requires dict) and enters code repair; identical inputs re-executed. | Application recovery routing, not a framework command to retrain. |
| C3 | Same cases, structured_output tool errors | Model includes forbidden required_pass_citations field; schema correctly rejects it. | Model/protocol problem. Do not weaken schema. |
| C4 | Same cases, correction aid=3 | Correction Session created but no model request admitted; input exceeds remaining lease. | Normal budget protection. No claim that model failed a second correction response. |
| C5 | V0.1 Single, 106185/120000 used; next input reserve 20088 > 13815 | Context capacity differs from cumulative request authorization; V0.2 uses public history_trigger_tokens and external memory. | Normal protection; reject budget bug hypothesis. |
| C6 | V0.2 r2 Single free-text progress summary | agent_run allows text completion; final_prompt reasserts current Controller state. | Application protocol adaptation, not proof of lost context. |
| C7 | EDMA-5 T2-r1-single, T5-r2-single | History-reading and citation whitelist disagreement leads repeated rejected operations. | No demonstrated useful call blocked by mistake; loop protection not accused. |
| C8 | EDMA-5 T5-r2-multi/e002 | Valid derived quadratic feature rejected by Auditor; repeated inputs later accepted. | Semantic model false alarm, separate from missing assessment cases. |
| C9 | Corrected T5-r1-single self-review | Audit prose invents validation numbers despite valid references; trusted selection remains correct. | Model reasoning limitation; not fixed by richer execution outcomes. |
| C10 | V0.1 smoke unsupported imports, dict/attribute and code-filename confusion | Contracts/templates and deterministic preflight improve application reliability. | Application/model constraints; not core defects. |
| C11 | V0.2 task/profile reads advertised but denied | EDMA permission implementation fixed using public tools. | Application error. |
| C12 | Single-Compressed context metrics, external memory, repeated evidence | Shaping is observable; source supports thresholds, pinned context and public RunControl. No verified loss of a critical constraint. | Further research candidate only; 40% organization difference is not causal evidence of a shaper defect. |
| C13 | State-dependent custom tools | ToolRuntime.observations/ToolFacts and loop_workspace_observer already provide progress hooks. No new EDMA false-positive case. | Existing extension is a counterexample to “only native filesystem tools can report progress.” |
| C14 | Formal T4/T5 connection failures and unknown usage | Provider/environment failures; full reservations retained. | Not a core bug. |
| C15 | First compensation batch, all three zero-request launches | New funding facade incorrectly presented 600K as cumulative transport cap. Corrected host harness; old records preserved. | Our application harness error, not OpenCollab. |
| C16 | MVP upstream-attempt.xml, snapshot child still running; isolated retry passed | Current independent rerun passes too. Current targeted suite has two missing-Git setup failures. | Preserve failures; no reproducible core defect established. |
| C17 | Upstream PR281: correction budget reuse, timed capture, RunControl prompt provenance, tool presets | Active upstream work; EDMA uses explicit tool lists and live directives. | Do not re-report known work or infer an EDMA effect without a trace. |

Historical stage sources: ../v01-analysis.zh-CN.md, ../v02-analysis.zh-CN.md, ../edma5-failure-analysis.md, ../edma5-infrastructure-replacement.zh-CN.md and ../../docs/v02-framework-investigation.md. The four deeply inspected cases are indexed in historical-evidence-index.json.
