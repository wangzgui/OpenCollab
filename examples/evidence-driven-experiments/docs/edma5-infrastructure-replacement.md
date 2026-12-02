# Post-hoc EDMA-5 infrastructure replacements

[English findings](../verification/edma5-infrastructure-replacement.md) ·
[Chinese findings](../verification/edma5-infrastructure-replacement.zh-CN.md) ·
[All evidence](../verification/edma5-infrastructure-replacement/evidence-index.json).

The work is complete. There are 30 original formal records, three zero-request
host-harness startup failures, and three separately authorized corrected
replacements. The corrected runs all delivered and passed deterministic training
reproduction. These commands document the approved work; they do not authorize
another run, a different cell, a budget increase, or an automatic retry.

## Boundaries and files

`benchmarks/edma5/infrastructure_replacement.py` is host orchestration, outside
the frozen application and Agent tools. It reuses `EvaluationLedger`, native
`create_transport`, `run_with_opencollab`, `DockerRunner`, `Repository` and the
external submission adapter. `replacement_analysis.py` uses the unchanged
`extract_run` and produces A=original 30, B=adjusted 30 and C=operational 36.

The existing ledger retains its 6.2M authorization, original 530 calls and 15
pair records. Supplemental batch records are appended. The host adds an atomic
600K subcap and once-only attempt tracking. It does not reset historical usage.
The new funding observation covers the new 600K scope; the actual native
transport still receives the real 6.2M ledger. The first defective facade and
the corrected executed harness are preserved as exact `.py.txt` artifacts.

Only the three prescribed T4/T5 cells can be selected. Every input, split,
scientific application digest, dependency version and image is checked against
the original manifest. Task image tags are resolved before comparison. No
original experiment memory or outcome is part of an Agent prompt. Provider
failures do not invoke model retries or model fallback. Unknown connection
usage retains its full reservation under the user's existing policy; unknown
authentication, usage overruns and other unreviewed states stop admission.

## Historical preparation and execution interface

The initial `prepare` wrote the original supplemental manifest. After its
zero-request failure, the user explicitly approved corrected identities ending
in `-infra-replacement-corrected`, once each. Both the proposed and authorized
manifests are archived; the original authorization remains unmodified.

The portable interface is shown below with private path placeholders. Supply a
current, verified **dedicated** GLM-4.6V funding observation; neither generic
resources nor cash are authorized. Configure the credential only through the
existing protected host environment, never as a command argument or task field.

```bash
python benchmarks/edma5/infrastructure_replacement.py prepare \
  --manifest /private/edma5/original-manifest.json \
  --ledger /private/edma5/study-ledger.json \
  --funding /private/edma5/replacement-funding.json \
  --output /private/edma5/corrected-replacements \
  --suffix=-infra-replacement-corrected \
  --batch-id edma5-infra-replacement-corrected-20261203
```

Preparation defaults to unapproved and makes no model requests. Authorization
must refer to the concrete identities and retain the proposal. `run` refuses an
unapproved manifest, an already admitted batch or an already attempted output.
The completed real ledger no longer has the historical 530-call preparation
baseline, so it cannot silently prepare or launch this batch again.

```bash
python benchmarks/edma5/infrastructure_replacement.py run \
  --manifest /private/edma5/corrected-replacements/manifest-authorized.json \
  --ledger /private/edma5/study-ledger.json \
  --funding /private/edma5/replacement-funding.json
```

The protected Windows-to-WSL launchers are archived as text. They load the local
credential without displaying it, pass it to the trusted Python process only,
and restore the invoking process environment. `create_transport` consumes its
environment copy before any candidate starts. The Candidate Runner's network,
mount, credential, CPU/memory and timeout restrictions remain unchanged.

## Reproduction and analysis: no model requests

Restore the exact private worker image and complete run archives, as documented
in [the original usage guide](edma5-usage.md). Public extracts omit input data,
evaluation labels and serialized models. They are not complete replay folders.
The manifests record the actual local frozen paths; a different machine needs
the archived paths or an explicitly documented path-only restoration mapping.
Do not edit the preserved original manifests or claim a public extract alone
can replay training.

```bash
python -m edma.evaluation reproduce \
  --manifest /private/edma5/corrected-replacements/manifest-authorized.json \
  --runs /private/edma5/corrected-replacements/runs

python benchmarks/edma5/replacement_analysis.py \
  --original-results /private/edma5/original-analysis/results.jsonl \
  --manifest /private/edma5/corrected-replacements/manifest-authorized.json \
  --startup-manifest /private/edma5/initial-replacements/manifest.json \
  --ledger /private/edma5/study-ledger.json \
  --output /private/edma5/new-offline-analysis-directory
```

Analysis requires all recorded repositories, keeps missing predictions missing,
and preserves all operational costs. It never pools prediction metrics across
tasks. C includes all 36 records, including original connection failures and
zero-request harness failures. Only B substitutes the explicitly mapped cells.
Reproduction reruns selected validation training; it is not a new LLM repeat.

## Tests and publication

```bash
EDMA_DOCKER_TESTS=1 EDMA_BOOSTING_TESTS=1 python -m pytest -q
python -m ruff check benchmarks/edma5 tests/test_infrastructure_replacement.py \
  tests/test_replacement_analysis.py
```

The archived full enabled result is 123 passed with zero skipped. Tests include
history preservation, refusal of duplicate attempts, atomic incremental limits,
unknown usage retention, resolved image identity, real SDK admission against
historical spend with mocked HTTP, missing scores, paired selection and full
operational cost retention. Test doubles are used only offline; corrected run
records contain 45 actual official API requests.

`PUBLICATION.json` manifests hash every exported byte and list lossless parts
for oversized ledger/trace files. Concatenate parts in order to recover the
original bytes and verify their SHA-256. Candidate snapshots use `.py.txt` so
failed or generated code is evidence rather than an importable project module.
Credentials, raw CSVs, private labels and model binaries are excluded. The
supplemental evidence index references, rather than overwrites, the original
30-run index. No Kaggle submission, upstream issue or pull request is created.

Some exact evidence paths exceed traditional Windows path limits. Windows Git
can index them with the per-command `-c core.longpaths=true` option; Linux/WSL
remains the supported execution host. No operating-system setting is required.
