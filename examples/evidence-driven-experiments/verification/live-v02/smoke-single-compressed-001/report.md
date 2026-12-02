# Experiment report

Stop reason: `budget exhausted before model call: conservative input reservation requires 8617 of 5395 remaining tokens, leaving no output headroom`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `None`; submission: `None`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8541666666666666 | 7.845 |
| e002 | interrupted | None | 8.619 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 54605,
  "token_ceiling": 60000,
  "conservative_cost_upper_estimate": 0.43684,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 81.40392554900006,
  "execution_seconds": 23.79041449800002,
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
    "value": 0.9375,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.96,
          "recall": 0.9230769230769231,
          "f1-score": 0.9411764705882353,
          "support": 26.0
        },
        "1": {
          "precision": 0.9130434782608695,
          "recall": 0.9545454545454546,
          "f1-score": 0.9333333333333333,
          "support": 22.0
        },
        "accuracy": 0.9375,
        "macro avg": {
          "precision": 0.9365217391304348,
          "recall": 0.9388111888111889,
          "f1-score": 0.9372549019607843,
          "support": 48.0
        },
        "weighted avg": {
          "precision": 0.9384782608695653,
          "recall": 0.9375,
          "f1-score": 0.9375816993464051,
          "support": 48.0
        }
      },
      "confusion_matrix": [
        [
          24,
          2
        ],
        [
          1,
          21
        ]
      ],
      "errors": 3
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
