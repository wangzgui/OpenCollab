# Experiment report

Stop reason: `budget exhausted before model call: conservative input reservation requires 20088 of 13815 remaining tokens, leaving no output headroom`
Mode: `single`; metric: `accuracy`
Complete task success: `False`; internal: `False`; external: `False`; submission: `False`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | failed | None | 7.680 |
| e002 | interrupted | None | 11.013 |

Selected experiment: `None`

## Resources

```json
{
  "tokens": 106185,
  "token_ceiling": 120000,
  "conservative_cost_upper_estimate": 0.84948,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 71.02055784500044,
  "execution_seconds": 18.692321197000638,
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
