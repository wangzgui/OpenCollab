# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 9.015 |
| e002 | accepted | 0.9056774214466357 | 8.949 |
| e003 | accepted | 0.9020361550821019 | 8.108 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 108573,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.651438,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 168.426446683,
  "execution_seconds": 42.163515033000294,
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
    "value": 0.9257174456556982,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9879376780030156,
          "recall": 0.9984761259735861,
          "f1-score": 0.993178947368421,
          "support": 5906.0
        },
        "1": {
          "precision": 0.7096774193548387,
          "recall": 0.23404255319148937,
          "f1-score": 0.352,
          "support": 94.0
        },
        "accuracy": 0.9865,
        "macro avg": {
          "precision": 0.8488075486789272,
          "recall": 0.6162593395825378,
          "f1-score": 0.6725894736842105,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9835782672841942,
          "recall": 0.9865,
          "f1-score": 0.9831338105263158,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5897,
          9
        ],
        [
          72,
          22
        ]
      ],
      "errors": 81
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
