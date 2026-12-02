# Experiment report

Stop reason: `budget exhausted before model call: conservative input reservation requires 8256 of 8003 remaining tokens, leaving no output headroom`
Mode: `single`; metric: `accuracy`
Complete task success: `False`; internal: `False`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | interrupted | None | 0.000 |

Selected experiment: `None`

## Resources

```json
{
  "tokens": 21997,
  "token_ceiling": 30000,
  "conservative_cost_upper_estimate": 0.13198200000000002,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 20.050899784999956,
  "execution_seconds": 0.0,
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
