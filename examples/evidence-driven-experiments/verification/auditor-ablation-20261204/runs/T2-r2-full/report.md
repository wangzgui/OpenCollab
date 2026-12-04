# Experiment report

Stop reason: `insufficient_completion_reserve`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6489663516853849 | 54.769 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 49055,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.29433,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 154.12856670300062,
  "execution_seconds": 71.51068691599903,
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
    "value": 0.6141078838174274,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.5949367088607594,
          "recall": 0.6266666666666667,
          "f1-score": 0.6103896103896104,
          "support": 75.0
        },
        "1": {
          "precision": 0.5535714285714286,
          "recall": 0.5740740740740741,
          "f1-score": 0.5636363636363636,
          "support": 54.0
        },
        "2": {
          "precision": 0.660377358490566,
          "recall": 0.625,
          "f1-score": 0.6422018348623854,
          "support": 112.0
        },
        "accuracy": 0.6141078838174274,
        "macro avg": {
          "precision": 0.6029618319742513,
          "recall": 0.6085802469135803,
          "f1-score": 0.6054092696294532,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.6160803919433923,
          "recall": 0.6141078838174274,
          "f1-score": 0.6146978834861891,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          47,
          10,
          18
        ],
        [
          5,
          31,
          18
        ],
        [
          27,
          15,
          70
        ]
      ],
      "errors": 93
    },
    "warnings": [
      "1 identical feature hashes cross evaluation boundaries: review repeated-entity semantics; not by itself proof of leakage",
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
    "metric": "accuracy",
    "value": null,
    "partition": "external",
    "error_analysis": {},
    "warnings": [
      "1 identical feature hashes cross evaluation boundaries: review repeated-entity semantics; not by itself proof of leakage",
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "submission": {
    "passed": true,
    "rows": 824,
    "columns": [
      "id",
      "outcome"
    ],
    "type": "label"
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
