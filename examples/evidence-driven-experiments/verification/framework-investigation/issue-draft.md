# Draft only — enhancement template

**Suggested title:** Expose per-call outcomes and RunControl for native schema-based Workflow agents

**Template:** feature_request.yml · **Label:** enhancement · **Status:** awaiting user review; not submitted

## Problem

I use OpenCollab for a controlled tabular-experiment application with schema-based Planner/Auditor calls and deterministic validation. I would like native schema capture/correction to compose with the per-call outcome and runtime control available on ctx.agent_run.

On 0.9.6 / 0d041faca476124d27f9e1d8ce9090decbfc166b (also current main at investigation time), ctx.agent(schema=...) returns a dict or None, whereas ctx.agent_run returns WorkflowAgentResult and accepts RunControl but has no schema parameter.

This is an API enhancement request, not a claim that None violates the documented contract or that all diagnostics are lost. ctx.sessions, agent_failures, pending_cleanup_tasks, wait_for_pending_cleanup and saved traces are real alternatives. They help reconstruct outcomes, especially sequentially. However, callers must assemble the logical result of exploration/correction and do not have the same direct runtime-control composition.

### Real application motivation

In T3-r2-multi/e001, T2-r2-multi/e001 and T5-r3-multi/e001, the model included an unsupported output field. Native validation correctly rejected it. Exploration then exhausted input headroom; a correction Session was created but made no model request because it also could not fit the remaining allowance.

Our Controller subsequently treated the absent assessment as code-repair work, causing three unchanged experiment attempts (five training jobs including CV), approximately 38.00 Docker-run seconds, and three extra Executor requests totaling 8,392 reported tokens. This recovery decision is our application policy, not an instruction from OpenCollab. A richer API could help us route audit-only recovery; the policy would still need fixing. We do not attribute all failed-audit cost or claim measured savings to this proposal.

### Reproduction and actual behavior

The [standalone probe](https://github.com/wangzgui/OpenCollab/blob/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/framework-investigation/reproductions/structured_call_probe.py) uses the real SDK and deterministic injected Provider responses, with no data, Docker or paid API. [Raw results and counterexamples](https://github.com/wangzgui/OpenCollab/tree/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/framework-investigation/raw-results/final-probe-002) and the [full investigation](https://github.com/wangzgui/OpenCollab/blob/feat/evidence-driven-experiments/examples/evidence-driven-experiments/verification/framework-investigation.md) accompany it. Run:

```bash
python structured_call_probe.py --output /tmp/opencollab-structured-probe
```

Tested with Python 3.11.14 on WSL Linux, OpenCollab 0.9.6, openai 2.36.0 and httpx 0.28.1. Dependencies are the existing pinned runtime. All Usage(10,3) values are simulated.

- Valid capture returns a dict; prose followed by unsuccessful correction returns None.
- Invalid outputs in both passes, timeout, context overflow and budget stop can return None with an empty exception list.
- Public Session state/snapshots distinguish several of these outcomes; diagnostics are not claimed absent.
- Invalid schema definitions raise ValueError; caller cancellation propagates.
- agent_run exposes stopped/timeout or budget reasons and bounded cleanup.
- A custom schema-bearing capture tool with agent_run works, but the caller owns capture/correction behavior. Direct use of reserved structured_output is rejected.

Full evidence and negative controls accompany the draft. The historical Python return was not directly logged; its None value is inferred from accepted-capture absence, terminal snapshots and the pinned source branches.

## Proposed solution

Provide a backward-compatible opt-in structured result API, or schema support on agent_run, reusing native capture/correction. A logical result could include validated value, stable reason category, attempt/session IDs, usage and grants, cleanup/workspace readiness, and sanitized diagnostics. Accept RunControl across both passes.

Preserve one shared budget/deadline, correct usage attribution, caller cancellation and cleanup ownership. Successful capture cancellation must not be reported as user failure. Do not relax schemas, retry limits or hard budgets. Existing agent(schema) return behavior should remain unchanged.

Implementation and benchmark improvement are intentionally deferred pending feedback. Regression scenarios should cover successful capture, invalid/missing capture, correction refusal, timeout, overflow, filtering, build failure, same-label concurrent calls, cancellation and late usage/cleanup.

## Alternatives considered

1. Inspect ctx.sessions and agent_failures before/after a call, and load native snapshots/journals. Feasible today; requires caller-side correlation and interpretation.
2. Use a custom capture Tool with agent_run. Verified working; duplicates orchestration/correction policy if native behavior is needed.
3. Change EDMA to preserve validated artifacts and retry audit only. Necessary application improvement regardless of a framework API change.
4. Parse free-text logs. Useful diagnostically, less convenient as a stable recovery interface.

Related merged PRs: [201](https://github.com/RISE-X-Lab/OpenCollab/pull/201), [202](https://github.com/RISE-X-Lab/OpenCollab/pull/202), [236](https://github.com/RISE-X-Lab/OpenCollab/pull/236), [159](https://github.com/RISE-X-Lab/OpenCollab/pull/159). Active [PR281](https://github.com/RISE-X-Lab/OpenCollab/pull/281) addresses other correction/budget lifecycle cases; its inspected head still has the API split above.
