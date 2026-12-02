# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6489663516853849 | 23.543 |
| e002 | accepted | 0.6630833525093344 | 25.712 |
| e003 | accepted | 0.6610934471961664 | 26.840 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 62989,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.377934,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 231.97777307,
  "execution_seconds": 94.88756098400017,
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
    "value": 0.6307053941908713,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.5666666666666667,
          "recall": 0.68,
          "f1-score": 0.6181818181818182,
          "support": 75.0
        },
        "1": {
          "precision": 0.64,
          "recall": 0.5925925925925926,
          "f1-score": 0.6153846153846154,
          "support": 54.0
        },
        "2": {
          "precision": 0.6831683168316832,
          "recall": 0.6160714285714286,
          "f1-score": 0.647887323943662,
          "support": 112.0
        },
        "accuracy": 0.6307053941908713,
        "macro avg": {
          "precision": 0.62994499449945,
          "recall": 0.6295546737213404,
          "f1-score": 0.6271512525033652,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.637240047656218,
          "recall": 0.6307053941908713,
          "f1-score": 0.6313601073696918,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          51,
          8,
          16
        ],
        [
          6,
          32,
          16
        ],
        [
          33,
          10,
          69
        ]
      ],
      "errors": 89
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
