# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 6.557 |
| e002 | accepted | 0.9020361550821019 | 7.308 |
| e003 | accepted | 0.8978689180134158 | 7.125 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 109083,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.654498,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 143.81455342799927,
  "execution_seconds": 36.02624664599898,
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
    "value": 0.9140929527130722,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9879214896829391,
          "recall": 0.9971215712834406,
          "f1-score": 0.9925002106682397,
          "support": 5906.0
        },
        "1": {
          "precision": 0.5641025641025641,
          "recall": 0.23404255319148937,
          "f1-score": 0.3308270676691729,
          "support": 94.0
        },
        "accuracy": 0.9851666666666666,
        "macro avg": {
          "precision": 0.7760120268927516,
          "recall": 0.615582062237465,
          "f1-score": 0.6616636391687063,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9812816598488465,
          "recall": 0.9851666666666666,
          "f1-score": 0.9821339980945877,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5889,
          17
        ],
        [
          72,
          22
        ]
      ],
      "errors": 89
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
