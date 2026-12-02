# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `mae`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 10.42642071931725 | 7.618 |
| e002 | accepted | 10.467667632333105 | 7.512 |
| e003 | accepted | 10.283155012609038 | 7.280 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 73690,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.44214000000000003,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 162.74390780500016,
  "execution_seconds": 31.150109694000093,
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
    "value": 7.8376426528920895,
    "partition": "holdout",
    "error_analysis": {
      "mean_residual": -0.1894859687374352,
      "absolute_error_quantiles": [
        7.7066744044599425,
        12.884709723549237,
        28.783850565608034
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
