# Experiment report

Stop reason: `planning_failure_limit`
Mode: `multi`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.6110308285163777 | 7.523 |
| e002 | failed | None | 0.000 |

Selected experiment: `e001`

## Resources

```json
{
  "tokens": 113233,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.905864,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 127.33819696400042,
  "execution_seconds": 23.597559725000792,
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
    "value": 0.6223506743737958,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.768361581920904,
          "recall": 0.807920792079208,
          "f1-score": 0.7876447876447876,
          "support": 505.0
        },
        "1": {
          "precision": 0.6169871794871795,
          "recall": 0.6239870340356564,
          "f1-score": 0.6204673650282031,
          "support": 617.0
        },
        "2": {
          "precision": 0.4593406593406593,
          "recall": 0.359106529209622,
          "f1-score": 0.4030858244937319,
          "support": 582.0
        },
        "3": {
          "precision": 0.8708791208791209,
          "recall": 0.4876923076923077,
          "f1-score": 0.6252465483234714,
          "support": 650.0
        },
        "4": {
          "precision": 0.6528013582342954,
          "recall": 0.9505562422744128,
          "f1-score": 0.774031202818319,
          "support": 809.0
        },
        "5": {
          "precision": 0.5485436893203883,
          "recall": 0.465979381443299,
          "f1-score": 0.5039018952062431,
          "support": 485.0
        },
        "6": {
          "precision": 0.45918367346938777,
          "recall": 0.5357142857142857,
          "f1-score": 0.4945054945054945,
          "support": 504.0
        },
        "accuracy": 0.6223506743737958,
        "macro avg": {
          "precision": 0.6251567518074194,
          "recall": 0.6044223674926845,
          "f1-score": 0.6012690168600358,
          "support": 4152.0
        },
        "weighted avg": {
          "precision": 0.6328757082085363,
          "recall": 0.6223506743737958,
          "f1-score": 0.6120928756585848,
          "support": 4152.0
        }
      },
      "confusion_matrix": [
        [
          408,
          96,
          0,
          0,
          0,
          1,
          0
        ],
        [
          117,
          385,
          2,
          0,
          0,
          103,
          10
        ],
        [
          1,
          1,
          209,
          23,
          124,
          8,
          216
        ],
        [
          0,
          0,
          46,
          317,
          285,
          0,
          2
        ],
        [
          0,
          0,
          36,
          2,
          769,
          0,
          2
        ],
        [
          5,
          117,
          46,
          3,
          0,
          226,
          88
        ],
        [
          0,
          25,
          116,
          19,
          0,
          74,
          270
        ]
      ],
      "errors": 1568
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
