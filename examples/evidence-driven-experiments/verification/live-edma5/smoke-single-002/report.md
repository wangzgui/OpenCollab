# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 1.0 | 8.056 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 25501,
  "token_ceiling": 50000,
  "conservative_cost_upper_estimate": 0.153006,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 38.42417700500005,
  "execution_seconds": 15.790539033999949,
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
      "finite_predictions": true,
      "valid_probabilities": true,
      "class_domain": true
    },
    "metric": "accuracy",
    "value": 1.0,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 1.0,
          "recall": 1.0,
          "f1-score": 1.0,
          "support": 12.0
        },
        "1": {
          "precision": 1.0,
          "recall": 1.0,
          "f1-score": 1.0,
          "support": 12.0
        },
        "accuracy": 1.0,
        "macro avg": {
          "precision": 1.0,
          "recall": 1.0,
          "f1-score": 1.0,
          "support": 24.0
        },
        "weighted avg": {
          "precision": 1.0,
          "recall": 1.0,
          "f1-score": 1.0,
          "support": 24.0
        }
      },
      "confusion_matrix": [
        [
          12,
          0
        ],
        [
          0,
          12
        ]
      ],
      "errors": 0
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
