# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `mae`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 10.467667632333105 | 7.838 |
| e002 | accepted | 10.438222976245667 | 7.897 |
| e003 | accepted | 14.790957514820652 | 8.086 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 52358,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.314148,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 104.37772687899997,
  "execution_seconds": 32.29560159299763,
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
      "transform_contract": true,
      "row_alignment": true,
      "prediction_shape": true,
      "finite_predictions": true
    },
    "metric": "mae",
    "value": 8.023383399472104,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": -0.33863832045499587,
      "absolute_error_quantiles": [
        7.491978595792091,
        13.217206978091045,
        54.0932554568203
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
