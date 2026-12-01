# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `rmse`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 75.6392051783995 | 6.878 |
| e002 | accepted | 51.10314502902913 | 9.358 |
| e003 | accepted | 54.15247390781956 | 8.129 |

Selected experiment: `e002`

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
  "wall_seconds": 34.948180215999855,
  "execution_seconds": 31.208029976000034,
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
      "finite_predictions": true
    },
    "metric": "rmse",
    "value": 54.03085309500451,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": 7.864865816962469,
      "absolute_error_quantiles": [
        35.355083943348774,
        88.55118367165306,
        152.034861941439
      ]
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
