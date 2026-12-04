# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6670783114891877 | 26.375 |
| e002 | accepted | 0.6680762608255056 | 23.930 |
| e003 | accepted | 0.6650672094780856 | 24.363 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 32023,
  "token_ceiling": 100000,
  "conservative_cost_upper_estimate": 0.192138,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 153.12162643200008,
  "execution_seconds": 90.91275105800105,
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
    "value": 0.6473029045643154,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.6091954022988506,
          "recall": 0.7066666666666667,
          "f1-score": 0.654320987654321,
          "support": 75.0
        },
        "1": {
          "precision": 0.6346153846153846,
          "recall": 0.6111111111111112,
          "f1-score": 0.6226415094339622,
          "support": 54.0
        },
        "2": {
          "precision": 0.6862745098039216,
          "recall": 0.625,
          "f1-score": 0.6542056074766355,
          "support": 112.0
        },
        "accuracy": 0.6473029045643154,
        "macro avg": {
          "precision": 0.643361765572719,
          "recall": 0.6475925925925926,
          "f1-score": 0.6437227015216395,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.6507121619903892,
          "recall": 0.6473029045643154,
          "f1-score": 0.6471690606675984,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          53,
          5,
          17
        ],
        [
          6,
          33,
          15
        ],
        [
          28,
          14,
          70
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
