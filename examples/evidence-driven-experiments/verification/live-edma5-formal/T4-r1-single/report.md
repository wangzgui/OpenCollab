# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `mae`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 10.42642071931725 | 7.831 |
| e002 | accepted | 10.306357189273658 | 7.106 |
| e003 | accepted | 14.810742559401026 | 7.299 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 103405,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.62043,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 164.9559254400001,
  "execution_seconds": 29.750531410999884,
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
    "metric": "mae",
    "value": 7.735746539243671,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": 0.07287965402955907,
      "absolute_error_quantiles": [
        7.539958458875887,
        13.08156276806217,
        29.453006257396694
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
- Provider resource-package consumption and cash charges require billing reconciliation
