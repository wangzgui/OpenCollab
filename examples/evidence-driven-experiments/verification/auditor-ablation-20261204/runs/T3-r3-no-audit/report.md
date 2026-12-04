# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 8.542 |
| e002 | accepted | 0.8167883724448991 | 8.859 |
| e003 | accepted | 0.8465435438897335 | 8.343 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 17795,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.10677,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 87.07163882900022,
  "execution_seconds": 43.070289662000505,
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
      "transform_contract": true,
      "row_alignment": true,
      "prediction_shape": true,
      "finite_predictions": true,
      "valid_probabilities": true,
      "class_domain": true
    },
    "metric": "roc_auc",
    "value": 0.8827085329740402,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9869477911646586,
          "recall": 0.9986454453098544,
          "f1-score": 0.9927621612523144,
          "support": 5906.0
        },
        "1": {
          "precision": 0.6666666666666666,
          "recall": 0.1702127659574468,
          "f1-score": 0.2711864406779661,
          "support": 94.0
        },
        "accuracy": 0.9856666666666667,
        "macro avg": {
          "precision": 0.8268072289156626,
          "recall": 0.5844291056336506,
          "f1-score": 0.6319743009651403,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9819300535475234,
          "recall": 0.9856666666666667,
          "f1-score": 0.9814574749633163,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5898,
          8
        ],
        [
          78,
          16
        ]
      ],
      "errors": 86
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
      "transform_contract": true,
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
