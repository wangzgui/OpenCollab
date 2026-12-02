# Experiment report

Stop reason: `planning_failure_limit`
Mode: `multi`; metric: `mae`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 10.42642071931725 | 6.610 |
| e002 | accepted | 10.264923422967545 | 6.879 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 65764,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.394584,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 110.28307067199967,
  "execution_seconds": 20.275155321000057,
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
    "value": 8.009846365020355,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": 0.017878766914943046,
      "absolute_error_quantiles": [
        7.87399570156661,
        13.22468841693526,
        36.09265955263454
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
