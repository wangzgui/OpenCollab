# Experiment report

Stop reason: `insufficient_input_and_output_headroom`
Mode: `multi`; metric: `mae`
Complete task success: `False`; internal: `False`; external: `False`; submission: `False`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | interrupted | None | 18.013 |

Selected experiment: `None`

## Resources

```json
{
  "tokens": 42558,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.255348,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 59.890054494999276,
  "execution_seconds": 18.013413669999863,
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
