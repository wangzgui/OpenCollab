# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.19484585741811175 | 8.133 |
| e002 | accepted | 0.8485067437379576 | 9.968 |
| e003 | accepted | 0.8723506743737958 | 22.098 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 64645,
  "token_ceiling": 120000,
  "conservative_cost_upper_estimate": 0.51716,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 166.16061334799997,
  "execution_seconds": 67.33429657399938,
  "note": "Conservative estimate uses the larger input/output rate; not a provider invoice. Unreported usage cannot be reconciled here."
}
```

## Final evaluation

```json
{
  "holdout": {
    "passed": true,
    "checks": {
      "execution_success": true,
      "sandbox_verified": true,
      "split_disjoint": true,
      "pipeline_builder_policy": true,
      "artifacts_complete": true,
      "code_identity": true,
      "declared_configuration": true,
      "row_alignment": true,
      "prediction_shape": true,
      "finite_predictions": true,
      "valid_probabilities": true,
      "class_domain": true
    },
    "metric": "accuracy",
    "value": 0.8872832369942196,
    "partition": "holdout",
    "error_analysis": {
      "confusion_matrix": [
        [
          468,
          36,
          0,
          0,
          0,
          1,
          0
        ],
        [
          39,
          534,
          0,
          0,
          0,
          33,
          11
        ],
        [
          1,
          1,
          510,
          17,
          7,
          10,
          36
        ],
        [
          0,
          0,
          19,
          628,
          2,
          0,
          1
        ],
        [
          0,
          0,
          1,
          2,
          805,
          1,
          0
        ],
        [
          1,
          72,
          14,
          0,
          0,
          333,
          65
        ],
        [
          0,
          15,
          34,
          3,
          0,
          46,
          406
        ]
      ],
      "errors": 468
    },
    "warnings": [
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "external": {
    "passed": true,
    "checks": {
      "execution_success": true,
      "sandbox_verified": true,
      "split_disjoint": true,
      "pipeline_builder_policy": true,
      "artifacts_complete": true,
      "code_identity": true,
      "declared_configuration": true,
      "row_alignment": true,
      "prediction_shape": true,
      "finite_predictions": true,
      "valid_probabilities": true,
      "class_domain": true
    },
    "metric": "accuracy",
    "value": null,
    "partition": "external",
    "error_analysis": {},
    "warnings": [
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "submission": {
    "passed": true,
    "rows": 13840,
    "columns": [
      "id",
      "NObeyesdad"
    ],
    "type": "label"
  }
}
```

## Evidence

See registry.json, events.jsonl, artifacts/ and opencollab/.

## Limitations

- No claim of causal benefit from agent roles before controlled experiments
- Static leakage checks are incomplete
- Adaptive validation comparisons are exploratory
- Provider resource-package consumption and cash charges require billing reconciliation
