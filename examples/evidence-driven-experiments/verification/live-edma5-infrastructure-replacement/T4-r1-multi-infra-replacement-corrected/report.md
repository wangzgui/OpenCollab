# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `mae`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 10.360437176681671 | 9.889 |
| e002 | accepted | 14.403562186051566 | 7.841 |
| e003 | accepted | 10.58682119385246 | 7.921 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 61757,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.370542,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 122.89917867199995,
  "execution_seconds": 33.005204613000046,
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
    "value": 7.731443728112887,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": 0.11616728829900361,
      "absolute_error_quantiles": [
        7.484161938527436,
        13.040756459630384,
        29.42815301941424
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
