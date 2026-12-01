# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `accuracy`
Complete task success: `False`; internal: `False`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | failed | None | 5.315 |

Selected experiment: `None`

## Resources

```json
{
  "tokens": 10526,
  "token_ceiling": 30000,
  "conservative_cost_upper_estimate": 0.08420799999999999,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 24.501274887000363,
  "execution_seconds": 5.315084243999991,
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
