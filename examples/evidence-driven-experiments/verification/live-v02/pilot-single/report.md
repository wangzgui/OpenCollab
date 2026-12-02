# Experiment report

Stop reason: `budget exhausted before model call: conservative input reservation requires 10037 of 5379 remaining tokens, leaving no output headroom`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | failed | None | 7.354 |
| e002 | accepted | 0.8670520231213873 | 11.335 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 194621,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 1.556968,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 216.215242881,
  "execution_seconds": 41.9531222770006,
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
    "value": 0.88126204238921,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9132947976878613,
          "recall": 0.9386138613861386,
          "f1-score": 0.92578125,
          "support": 505.0
        },
        "1": {
          "precision": 0.8712374581939799,
          "recall": 0.8444084278768234,
          "f1-score": 0.8576131687242798,
          "support": 617.0
        },
        "2": {
          "precision": 0.8439597315436241,
          "recall": 0.8642611683848798,
          "f1-score": 0.8539898132427843,
          "support": 582.0
        },
        "3": {
          "precision": 0.9573820395738204,
          "recall": 0.9676923076923077,
          "f1-score": 0.9625095638867636,
          "support": 650.0
        },
        "4": {
          "precision": 0.9926108374384236,
          "recall": 0.9962917181705809,
          "f1-score": 0.9944478716841456,
          "support": 809.0
        },
        "5": {
          "precision": 0.7521739130434782,
          "recall": 0.7134020618556701,
          "f1-score": 0.7322751322751323,
          "support": 485.0
        },
        "6": {
          "precision": 0.7450980392156863,
          "recall": 0.753968253968254,
          "f1-score": 0.7495069033530573,
          "support": 504.0
        },
        "accuracy": 0.88126204238921,
        "macro avg": {
          "precision": 0.8679652595281249,
          "recall": 0.8683768284763792,
          "f1-score": 0.8680176718808805,
          "support": 4152.0
        },
        "weighted avg": {
          "precision": 0.8804446534436188,
          "recall": 0.88126204238921,
          "f1-score": 0.8807161345911444,
          "support": 4152.0
        }
      },
      "confusion_matrix": [
        [
          474,
          30,
          0,
          0,
          0,
          1,
          0
        ],
        [
          43,
          521,
          2,
          0,
          0,
          45,
          6
        ],
        [
          1,
          0,
          503,
          21,
          5,
          10,
          42
        ],
        [
          0,
          0,
          19,
          629,
          1,
          0,
          1
        ],
        [
          0,
          0,
          1,
          1,
          806,
          1,
          0
        ],
        [
          1,
          43,
          14,
          0,
          0,
          346,
          81
        ],
        [
          0,
          4,
          57,
          6,
          0,
          57,
          380
        ]
      ],
      "errors": 493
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
