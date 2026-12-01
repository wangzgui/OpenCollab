# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `accuracy`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.5416666666666666 | 7.108 |
| e002 | accepted | 0.8541666666666666 | 7.941 |
| e003 | accepted | 0.9166666666666666 | 8.476 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 1200,
  "token_ceiling": 60000,
  "conservative_cost_upper_estimate": 0.0,
  "pricing": {
    "input_per_million": 0,
    "output_per_million": 0,
    "source": "TEST ONLY; scripted transport, no paid calls",
    "currency": "USD"
  },
  "wall_seconds": 36.33530351599984,
  "execution_seconds": 32.03731120299972,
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
    "value": 0.9375,
    "partition": "holdout",
    "error_analysis": {
      "confusion_matrix": [
        [
          24,
          2
        ],
        [
          1,
          21
        ]
      ],
      "errors": 3
    },
    "warnings": [
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  }
}
```

## Evidence

See registry.json, events.jsonl, artifacts/ and opencollab/.

## Limitations

- No claim of causal benefit from agent roles before controlled experiments
- Static leakage checks are incomplete
- Adaptive validation comparisons are exploratory
- No provider API is configured by this package
