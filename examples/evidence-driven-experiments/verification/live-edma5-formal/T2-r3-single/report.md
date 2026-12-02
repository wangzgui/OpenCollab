# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6670783114891877 | 20.745 |
| e002 | accepted | 0.6559882871061119 | 21.779 |
| e003 | accepted | 0.670120601238426 | 20.723 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 110840,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.66504,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 184.5701518830001,
  "execution_seconds": 77.29863841300175,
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
    "value": 0.6431535269709544,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.5977011494252874,
          "recall": 0.6933333333333334,
          "f1-score": 0.6419753086419753,
          "support": 75.0
        },
        "1": {
          "precision": 0.68,
          "recall": 0.6296296296296297,
          "f1-score": 0.6538461538461539,
          "support": 54.0
        },
        "2": {
          "precision": 0.6634615384615384,
          "recall": 0.6160714285714286,
          "f1-score": 0.6388888888888888,
          "support": 112.0
        },
        "accuracy": 0.6431535269709544,
        "macro avg": {
          "precision": 0.6470542292956086,
          "recall": 0.6463447971781305,
          "f1-score": 0.644903450459006,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.6467024004754724,
          "recall": 0.6431535269709544,
          "f1-score": 0.6432008133252946,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          52,
          2,
          21
        ],
        [
          6,
          34,
          14
        ],
        [
          29,
          14,
          69
        ]
      ],
      "errors": 86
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
