# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6670783114891877 | 21.403 |
| e002 | accepted | 0.6559882871061119 | 23.974 |
| e003 | accepted | 0.6197675841180373 | 26.555 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 119478,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.7168680000000001,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 266.6604769299993,
  "execution_seconds": 89.87524382400079,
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
    "value": 0.6473029045643154,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.6195652173913043,
          "recall": 0.76,
          "f1-score": 0.6826347305389222,
          "support": 75.0
        },
        "1": {
          "precision": 0.6521739130434783,
          "recall": 0.5555555555555556,
          "f1-score": 0.6,
          "support": 54.0
        },
        "2": {
          "precision": 0.6699029126213593,
          "recall": 0.6160714285714286,
          "f1-score": 0.641860465116279,
          "support": 112.0
        },
        "accuracy": 0.6473029045643154,
        "macro avg": {
          "precision": 0.6472140143520474,
          "recall": 0.6438756613756614,
          "f1-score": 0.6414983985517337,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.6502651818352194,
          "recall": 0.6473029045643154,
          "f1-score": 0.6451700285620017,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          57,
          2,
          16
        ],
        [
          6,
          30,
          18
        ],
        [
          29,
          14,
          69
        ]
      ],
      "errors": 85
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
