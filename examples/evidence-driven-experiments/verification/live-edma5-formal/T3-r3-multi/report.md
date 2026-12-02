# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 6.948 |
| e002 | accepted | 0.8465435438897335 | 6.989 |
| e003 | accepted | 0.8991045889142667 | 7.427 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 61158,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.366948,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 124.9354684330001,
  "execution_seconds": 38.31584173699957,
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
    "metric": "roc_auc",
    "value": 0.913530055983457,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9843333333333333,
          "recall": 1.0,
          "f1-score": 0.9921048210986058,
          "support": 5906.0
        },
        "1": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 94.0
        },
        "accuracy": 0.9843333333333333,
        "macro avg": {
          "precision": 0.49216666666666664,
          "recall": 0.5,
          "f1-score": 0.4960524105493029,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9689121111111111,
          "recall": 0.9843333333333333,
          "f1-score": 0.9765618455680609,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5906,
          0
        ],
        [
          94,
          0
        ]
      ],
      "errors": 94
    },
    "warnings": [
      "20 identical feature hashes cross evaluation boundaries: review repeated-entity semantics; not by itself proof of leakage",
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "external": {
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
    "metric": "roc_auc",
    "value": null,
    "partition": "external",
    "error_analysis": {},
    "warnings": [
      "20 identical feature hashes cross evaluation boundaries: review repeated-entity semantics; not by itself proof of leakage",
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "submission": {
    "passed": true,
    "rows": 90954,
    "columns": [
      "id",
      "probability_0",
      "probability_1"
    ],
    "type": "probability"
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
