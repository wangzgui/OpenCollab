# Experiment report

Stop reason: `single_agent_stopped`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.19484585741811175 | 7.863 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 62334,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.498672,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 132.01187201099947,
  "execution_seconds": 23.226572502000636,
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
    "value": 0.19484585741811175,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 505.0
        },
        "1": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 617.0
        },
        "2": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 582.0
        },
        "3": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 650.0
        },
        "4": {
          "precision": 0.19484585741811175,
          "recall": 1.0,
          "f1-score": 0.32614392259625075,
          "support": 809.0
        },
        "5": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 485.0
        },
        "6": {
          "precision": 0.0,
          "recall": 0.0,
          "f1-score": 0.0,
          "support": 504.0
        },
        "accuracy": 0.19484585741811175,
        "macro avg": {
          "precision": 0.027835122488301677,
          "recall": 0.14285714285714285,
          "f1-score": 0.046591988942321534,
          "support": 4152.0
        },
        "weighted avg": {
          "precision": 0.03796490815299914,
          "recall": 0.19484585741811175,
          "f1-score": 0.06354779223997274,
          "support": 4152.0
        }
      },
      "confusion_matrix": [
        [
          0,
          0,
          0,
          0,
          505,
          0,
          0
        ],
        [
          0,
          0,
          0,
          0,
          617,
          0,
          0
        ],
        [
          0,
          0,
          0,
          0,
          582,
          0,
          0
        ],
        [
          0,
          0,
          0,
          0,
          650,
          0,
          0
        ],
        [
          0,
          0,
          0,
          0,
          809,
          0,
          0
        ],
        [
          0,
          0,
          0,
          0,
          485,
          0,
          0
        ],
        [
          0,
          0,
          0,
          0,
          504,
          0,
          0
        ]
      ],
      "errors": 3343
    },
    "warnings": [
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
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "submission": {
    "passed": true,
    "rows": 13840,
    "columns": [
      "id",
      "NObeyesdad"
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
