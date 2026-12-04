# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 9.130 |
| e002 | accepted | 0.8526822704642233 | 8.407 |
| e003 | accepted | 0.8185247962764155 | 8.923 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 17805,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.10683000000000001,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 88.24731177900048,
  "execution_seconds": 44.08698189899951,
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
    "value": 0.8852249065141111,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9871129707112971,
          "recall": 0.9986454453098544,
          "f1-score": 0.9928457200572343,
          "support": 5906.0
        },
        "1": {
          "precision": 0.68,
          "recall": 0.18085106382978725,
          "f1-score": 0.2857142857142857,
          "support": 94.0
        },
        "accuracy": 0.9858333333333333,
        "macro avg": {
          "precision": 0.8335564853556485,
          "recall": 0.5897482545698208,
          "f1-score": 0.6392800028857599,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9823015341701534,
          "recall": 0.9858333333333333,
          "f1-score": 0.9817673275858615,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5898,
          8
        ],
        [
          77,
          17
        ]
      ],
      "errors": 85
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
