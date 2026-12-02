# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 8.043 |
| e002 | accepted | 0.8167883724448991 | 8.010 |
| e003 | accepted | 0.8526480463430627 | 9.120 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 63048,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.378288,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 152.58965701900001,
  "execution_seconds": 41.62408240200011,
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
    "value": 0.8888634709743427,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9872845909319057,
          "recall": 0.999153403318659,
          "f1-score": 0.9931835395102246,
          "support": 5906.0
        },
        "1": {
          "precision": 0.782608695652174,
          "recall": 0.19148936170212766,
          "f1-score": 0.3076923076923077,
          "support": 94.0
        },
        "accuracy": 0.9865,
        "macro avg": {
          "precision": 0.8849466432920399,
          "recall": 0.5953213825103933,
          "f1-score": 0.6504379236012662,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9840780019058565,
          "recall": 0.9865,
          "f1-score": 0.9824441768784107,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5901,
          5
        ],
        [
          76,
          18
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
