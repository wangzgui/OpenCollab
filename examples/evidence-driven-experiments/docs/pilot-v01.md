# EDMA V0.1 production integration and pilot protocol

This extends the first MVP. OpenCollab remains pinned to
`0d041faca476124d27f9e1d8ce9090decbfc166b`; its core is unchanged.
No actual provider result should be inferred from HTTP-mocked regression tests.

## Credential and billing prerequisites

Revoke any credential disclosed in chat. Supply a newly rotated key only through
`OPENCOLLAB_API_KEY` in the Linux process running EDMA. Do not put it in task JSON,
command arguments, prompts, trace files or the repository. EDMA does not load `.env`.
The repository ignores `.env` and `.env.*`; check any local credential file with
`git check-ignore` before use. Never put a real credential into a tracked example.

For an interactive Linux terminal, this avoids putting the value into shell history:

```bash
read -rsp 'New BigModel key: ' OPENCOLLAB_API_KEY; echo
export OPENCOLLAB_API_KEY
```

The production boundary removes the variable from its own environment after reading
it. Only the native HTTP client owns the value. The Workflow client receives a dummy
transport-owned placeholder; neither agents nor Docker subprocesses receive the key.
HTTP client debug logs are disabled. Errors expose categories, not HTTP bodies or
headers. Responses are scrubbed before returning to the framework, and completed
run files are scanned for the active credential and its components before publication.
These mechanisms do not repair a credential already disclosed elsewhere.

Copy `tasks/funding.example.json` **outside the repository**. Confirm its model,
actual expiry date, applicable API resource, remaining allowance and platform cash
spending controls from the account console. A console-verified applicable resource
package covering the complete authorized study is also an accepted funding basis; this
does not assert that the platform has disabled cash spending. Record that distinction.
Only then set its confirmation fields.
The example intentionally fails validation. This is a user attestation: EDMA cannot
independently verify private resource-package balances or cash deductions through
the public model endpoint. Read-only authenticated console verification can supply
`resource_package_verified=true` and `verification_source="authenticated BigModel resource-package console"`.
Without an applicable verified package or confirmed cash controls, stop live requests.
Requests stop before expiry, with a full provider-timeout buffer.

Official references, checked 2026-12-01:

- [GLM-4.5 family](https://docs.bigmodel.cn/cn/guide/models/text/glm-4.5):
  native `thinking.type` supports enabled/disabled, default is enabled.
- [Official pricing](https://docs.bigmodel.cn/cn/guide/start/pricing.md):
  GLM-4.5-Air input <32K: CNY 0.8/M input, 0.16/M cached input,
  output 2/M below 0.2K or 6/M otherwise; input >=32K: 1.2/0.24/8 respectively.
  Cache storage is currently listed as free for a limited period; recheck before runs.
- [Chat Completions](https://docs.bigmodel.cn/api-reference/模型-api/对话补全.md):
  interrupted requests can still incur charges even without returned usage.

List-price estimation, free-package consumption and actual cash spending are
separate fields. Account-only fields remain null until reconciled with account
evidence. A successful API response is not evidence of a free-package deduction.
No credential is necessary to inspect these public documents.

## Native API integration

`provider.py` constructs a client through `OpenCollab.create_model_client()`.
Protocol normalization, SDK response parsing, native admission and framework usage
settlement remain OpenCollab responsibilities. The application wrapper adds the
study ledger, credential boundary and categorized failures. It is not a replacement
HTTP transport. Settings are fixed to `glm-4.5-air`, the official
`https://open.bigmodel.cn/api/paas/v4/` endpoint, Chat Completions, temperature 0,
disabled thinking, no streaming, no retries and no model fallback. BigModel documents
only `tool_choice=auto`; the wrapper converts required/named capture choices to auto
while SDK structured validation remains mandatory. A caller's `none` omits tools
from that request. Both groups use this same explicit policy. Returned model
identity must match. This model alias does not pin an immutable provider revision.

```bash
python -m edma.cli api-probe --funding /private/funding.json --output /private/api-probe
```

This exercises ordinary text, auto Function Calling, tool-result continuation
and actual SDK Workflow structured output. SDK schema output is a structured tool
submission, not a claim of provider-enforced `response_format=json_schema` support.
A separate post-pilot enabled-thinking text probe passed and returned reasoning
content (211 tokens); full enabled-thinking tool workflows remain unverified.
Both formal groups retained disabled thinking. The wire configuration is checked offline.
Never label pending probes as compatible before real responses are inspected.

Usage records preserve reported input/output counts, provider identity and timing.
Optional reasoning/cache fields are null when absent, rather than invented zeros.
Reasoning is a subset of output and cache reads are a subset of input; do not add
them again to the total. List-price estimates use the appropriate published tier.
Authorization uses the maximum published rate of CNY 8/M total tokens.

## Cumulative budget and failures

The durable ledger is `~/.local/state/edma/glm45air-pilot-v01.json`. Every live
entry point uses it. Initial authorization was 30K smoke + 120K pilot (150K).
Explicit user revisions increased smoke first to 60K, then 120K, and finally
doubled pilot to 240K. Current limits are **120,000 cumulative smoke/probe tokens,
240,000 pilot tokens, 120,000 per group and 360,000 overall**. Every revision is
recorded without deleting previous consumption. Do not reset the ledger to retry.
Each physical request reserves the native SDK's conservative request estimate,
plus 10% and 256 input tokens, and the authorized output allowance before network
I/O. Output is reduced when remaining headroom is smaller. Reported usage settles
the reservation. This application estimate is not the provider tokenizer or a billing guarantee.
It can stop a long-context request before its actual reported token allowance
would be exhausted; this conservative effect must be included in analysis.

An interrupted request, missing usage or over-reservation usage remains unreconciled
and blocks further requests, including requests from another process. Unknown
charges are not treated as zero. Authentication errors, timeouts and rate limits
are saved without raw messages and do not trigger automatic retries. Reconciliation
and any additional authorization require a human decision.

The initial implementation used raw UTF-8 byte reservations. Real smoke traces
showed native context reservations already substantially exceeded reported input;
stacking another byte-based estimate wasted available admission headroom. The
current policy reuses the native estimate and records its explicit safety margin
per request. Reservation policy changes never authorize additional consumption.

## Real-model smoke

Create the existing synthetic fixture, then copy its task JSON and set
`max_experiments=1`, `total_tokens<=30000` and `max_cost<=0.24` CNY. Keep an output
directory separate from the previous test-double runs.

```bash
python -m edma.cli run /private/smoke-task.json --phase smoke --mode multi \
  --max-output-tokens 1024 --funding /private/funding.json --output /private/real-smoke
```

Inspect actual tool calls, pipeline execution, validator, independent auditor,
framework status and application status before starting the pilot. Retain all
failed smoke attempts and include their usage in the cumulative smoke allowance.

Six real smoke runs exposed invalid card parameters, prohibited imports,
an undeclared estimator default override, descriptive rather than exact artifact
citations, and insufficient audit-stage admission headroom. Application fixes are
covered by recorded-output regression tests. The sixth run completed with real
generated code, Docker training, deterministic verification, evidence reads and
an independent PASS: 10,474 tokens, four calls. Earlier failures remain failures.
Smoke and probes cumulatively consumed 65,084 tokens before pilot execution.

Stage caps were adjusted uniformly from 8K to 16K before pilot freezing. The
fifth smoke's auditor had 5,659 tokens remaining after evidence reads, while its
next request required 7,369 conservative input tokens before output. The larger
stage cap leaves room for the required second call; no acceptance rule was relaxed.

## External task and generic submission

Use existing Kaggle credentials and accept the competition rules yourself when
required. EDMA does not bypass authentication or download published solutions.
Download `playground-series-s4e2` through the official client only after prerequisites
are satisfied. Keep the zip and CSVs outside Git. No leaderboard submission is made.
Copy `tasks/obesity-risk.example.json` next to the downloaded CSVs; dataset paths
in task JSON are relative to that JSON. Verify the actual CSV sizes/classes/fields
before accepting the stated competition dimensions.

The generic `id_column` is read as text, checked for uniqueness and missingness,
preserved in private identity snapshots and excluded from features. Internal row
identities remain separate. A copied sample submission defines output columns and
row ordering; its IDs must cover the external rows exactly. Labels are decoded.
`submission_type=probability` and `probability_columns` provide an explicit class
to output-column mapping for tasks requiring probabilities. No competition name
or target is embedded in the Workflow.

Internal success requires an accepted experiment and passed final holdout.
If external predictions were requested, complete success additionally requires
external verification and a valid submission. Partial final results survive errors.

## Frozen A/B pilot

After successful real smoke, freeze code, settings, image ID, input hashes and
the deterministic split identity. Both groups use this same manifest:

```bash
python -m edma.cli freeze-pilot /private/obesity/task.json --output /private/pilot-freeze.json
python -m edma.cli run /private/obesity/task.json --phase pilot --mode single \
  --pilot-freeze /private/pilot-freeze.json --funding /private/funding.json --output /private/pilot-single
python -m edma.cli run /private/obesity/task.json --phase pilot --mode multi \
  --pilot-freeze /private/pilot-freeze.json --funding /private/funding.json --output /private/pilot-multi
python -m edma.cli reproduce /private/pilot-single --output /private/pilot-single/reproduction
python -m edma.cli reproduce /private/pilot-multi --output /private/pilot-multi/reproduction
python -m edma.cli compare-pilot /private/pilot-single /private/pilot-multi --output /private/pilot-comparison
```

The two groups never receive each other's output. The ledger permits one pilot
run per group; failed attempts remain attempts. Model/session context is new for
each independent run. The template uses 60/20/20 stratified seed-42 splits,
3 experiments, one repair, at most 2 failed experiments, 900s total, 120s execution,
one CPU and 2GiB memory. The Docker image and Validator are identical.

Both live organizations have the same run-level physical model-call cap
`max_steps * max_experiments` (36 initially), total tokens and cost authorization.
Single has up to 36 session steps; each Multi session has up to 12, additionally
bounded by the same 36 physical-call cap. Multi stages are capped at 16K tokens;
Single retains a continuous context under its run budget. Single has all controller
tools; Multi roles have responsibility-specific subsets of the same tool
implementations. Context reset, stage caps and permission organization remain
confounders. Repair opportunities are enforced by the same Controller.

The holdout is evaluated only after selection and never returned to a planning
session. The selected pipeline is fitted on the fixed training partition for
holdout and external prediction; this pilot does not refit on all labeled data.
Pipeline fit wall time is measured separately from total container execution time.

This is one task and one independent run per group. No statistical significance,
broad generalization or isolated agent-count effect can be inferred. Finished
public competition data may be present in model pretraining; this cannot be ruled
out. Preserve all invalid proposals, audit rejections and failed executions.
Do not create an upstream issue until real evidence supports one.
