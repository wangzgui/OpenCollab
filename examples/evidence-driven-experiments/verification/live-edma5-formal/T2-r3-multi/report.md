# Experiment report

Stop reason: `max_experiments`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6489663516853849 | 20.726 |
| e002 | accepted | 0.6650277577770026 | 20.633 |
| e003 | accepted | 0.6730387624647444 | 21.949 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 67023,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.402138,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 173.42118301999926,
  "execution_seconds": 77.70388072699734,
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
    "value": 0.5809128630705395,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.5263157894736842,
          "recall": 0.6666666666666666,
          "f1-score": 0.5882352941176471,
          "support": 75.0
        },
        "1": {
          "precision": 0.5945945945945946,
          "recall": 0.4074074074074074,
          "f1-score": 0.4835164835164835,
          "support": 54.0
        },
        "2": {
          "precision": 0.6238532110091743,
          "recall": 0.6071428571428571,
          "f1-score": 0.6153846153846154,
          "support": 112.0
        },
        "accuracy": 0.5809128630705395,
        "macro avg": {
          "precision": 0.5815878650258177,
          "recall": 0.560405643738977,
          "f1-score": 0.5623787976729153,
          "support": 241.0
        },
        "weighted avg": {
          "precision": 0.586943369094033,
          "recall": 0.5809128630705395,
          "f1-score": 0.5773884402148987,
          "support": 241.0
        }
      },
      "confusion_matrix": [
        [
          50,
          1,
          24
        ],
        [
          15,
          22,
          17
        ],
        [
          30,
          14,
          68
        ]
      ],
      "errors": 101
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
