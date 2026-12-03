# Upstream duplicate search

Read-only checks on 2026-12-03. Machine records: upstream-search-results.json and pr281-api-check.json.

Current main equals the experimental pin 0d041faca476124d27f9e1d8ce9090decbfc166b. Local CONTRIBUTING.md and all three issue forms were read at this same version. The enhancement form requires Problem, Proposed solution and Alternatives considered; issue-draft.md follows it.

Initial searches also covered WorkflowAgentResult, observability, history shaping, custom tools, context compaction and Chinese structural/recovery terms. The retained refreshed snapshot includes eight broad PR searches (all states, maximum 100 matches each) and all four currently visible issues. Searches do not prove that deleted, withdrawn, private or unindexed discussions never existed.

| Record | Verified state | Relation |
|---|---|---|
| PR201 | merged | Introduced public RunControl on SDK agent/agent2. |
| PR202 | merged | Introduced ctx.agent_run and full per-instance results; directly relevant existing alternative. |
| PR212 | merged | Clarifies version, explicit budgets and aggregate usage events. |
| PR236 | merged | Preserves budget, cleanup and session result ownership. |
| PR159 | merged | Safe exception chains/errno diagnostics already exist; not re-proposed. |
| PR149 | merged | Tool-loop progress facts and bounded revalidation already exist. |
| PR281 | open, head f439c26c4de5f419f063dd06d6c0a30a8f9252eb | Contains substantial budget/correction/timing changes. Head API signatures still have no schema on agent_run or run_control on schema agent. The selected composition request is distinct, but should reference this active work. |
| Issue275 | closed, withdrawn | Original subject cannot be inferred from current withdrawn body. |
| Issue276 | closed | DONE/reactivation terminal events; a different tracked lifecycle issue. |
| Issue277 | closed | Unisolated shell boundary; not relevant to EDMA's restricted Runner. |
| Issue283 / PR284 | open | Qwen/vLLM startup system-message compatibility; not observed in this GLM task. |

Relevant URLs use https://github.com/RISE-X-Lab/OpenCollab/pull/NUMBER and /issues/NUMBER, with complete direct URLs in the JSON search record. PR201/202/281 conversation-comment reads returned empty lists at the initial check; this does not claim there are no review comments elsewhere.

No exact currently visible issue was found for native schema capture + per-call outcome/RunControl composition. Draft an enhancement rather than duplicate a runtime fix in PR281. No issue/comment/PR was created.
