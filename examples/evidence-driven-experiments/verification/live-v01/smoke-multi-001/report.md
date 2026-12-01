# Experiment report

Stop reason: `planning_failure_limit`
Mode: `multi`; metric: `accuracy`
Complete task success: `False`; internal: `False`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|

Selected experiment: `None`

## Resources

```json
{
  "tokens": 3863,
  "token_ceiling": 30000,
  "conservative_cost_upper_estimate": 0.030903999999999997,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 8.196815313000116,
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
