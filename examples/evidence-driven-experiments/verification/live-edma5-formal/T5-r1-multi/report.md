# Experiment report

Stop reason: `workflow_error:ProviderFailure`
Mode: `multi`; metric: `mae`
Complete task success: `False`; internal: `False`; external: `False`; submission: `False`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 142.831058879907 | 10.289 |
| e002 | interrupted | None | 9.974 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 25593,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.153558,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 97.64666709199992,
  "execution_seconds": 20.262451659999897,
  "note": "Conservative estimate uses the larger input/output rate; not a provider invoice. Unreported usage cannot be reconciled here."
}
```

## Final evaluation

```json
{}
```

## Evidence

See registry.json, events.jsonl, artifacts/ and opencollab/.

## Limitations

- No claim of causal benefit from agent roles before controlled experiments
- Static leakage checks are incomplete
- Adaptive validation comparisons are exploratory
- Provider resource-package consumption and cash charges require billing reconciliation
