# Experiment report

Stop reason: `workflow_error:ProviderFailure`
Mode: `multi`; metric: `mae`
Complete task success: `False`; internal: `False`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | interrupted | None | 4.826 |

Selected experiment: `None`

## Resources

```json
{
  "tokens": 7353,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.044118000000000004,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 25.026976432000083,
  "execution_seconds": 4.825884207999934,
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
