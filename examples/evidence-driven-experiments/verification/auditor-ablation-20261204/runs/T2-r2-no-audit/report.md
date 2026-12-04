# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6489663516853849 | 28.008 |
| e002 | accepted | 0.652023954742988 | 27.161 |
| e003 | accepted | 0.651987554706588 | 28.976 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 23212,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.139272,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 163.4037559090002,
  "execution_seconds": 103.6235042749995,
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
    "metric": "accuracy",
    "value": 0.6390041493775933,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.6219512195121951,
          "recall": 0.68,
          "f1-score": 0.6496815286624203,
          "support": 75.0
        },
        "1": {
          "precision": 0.559322033898305,
          "recall": 0.6111111111111112,
          "f1-score": 0.584070796460177,
          "support": 54.0
        },
        "2": {
          "precision": 0.7,
          "recall": 0.625,
          "f1-score": 0.660377358490566,
          "support": 112.0
        },
        "accuracy": 0.6390041493775933,
        "macro avg": {
          "precision": 0.6270910844701667,
          "recall": 0.6387037037037038,
          "f1-score": 0.6313765612043878,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.6441897564063199,
          "recall": 0.6390041493775933,
          "f1-score": 0.6399510448525912,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          51,
          10,
          14
        ],
        [
          5,
          33,
          16
        ],
        [
          26,
          16,
          70
        ]
      ],
      "errors": 87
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
      "transform_contract": true,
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
