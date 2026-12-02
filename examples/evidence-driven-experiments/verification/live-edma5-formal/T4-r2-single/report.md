# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `mae`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 10.42642071931725 | 9.192 |
| e002 | accepted | 15.715843530912098 | 8.213 |
| e003 | accepted | 15.818209933267541 | 8.633 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 99717,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.598302,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 205.4834547219998,
  "execution_seconds": 33.3288328539993,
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
    "value": 7.975336451666481,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": -0.16793051253914784,
      "absolute_error_quantiles": [
        7.544876394147348,
        13.192283592240186,
        35.2485430700376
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
