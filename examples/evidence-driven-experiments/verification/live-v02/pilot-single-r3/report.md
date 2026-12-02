# Experiment report

Stop reason: `max_experiments`
Mode: `single`; metric: `accuracy`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.19484585741811175 | 9.097 |
| e002 | accepted | 0.8588631984585742 | 9.211 |
| e003 | accepted | 0.8947495183044316 | 11.853 |

Selected experiment: `e003`

## Resources

```json
{
  "tokens": 94395,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 0.7551599999999999,
  "pricing": {
    "input_per_million": 1.2,
    "output_per_million": 8.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-01; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 152.45876139999928,
  "execution_seconds": 53.7576081369989,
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
    "value": 0.9077552986512524,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.9339805825242719,
          "recall": 0.9524752475247524,
          "f1-score": 0.9431372549019608,
          "support": 505.0
        },
        "1": {
          "precision": 0.8671875,
          "recall": 0.899513776337115,
          "f1-score": 0.883054892601432,
          "support": 617.0
        },
        "2": {
          "precision": 0.8862478777589134,
          "recall": 0.8969072164948454,
          "f1-score": 0.8915456874466268,
          "support": 582.0
        },
        "3": {
          "precision": 0.9707692307692307,
          "recall": 0.9707692307692307,
          "f1-score": 0.9707692307692307,
          "support": 650.0
        },
        "4": {
          "precision": 0.9950617283950617,
          "recall": 0.9962917181705809,
          "f1-score": 0.9956763434218654,
          "support": 809.0
        },
        "5": {
          "precision": 0.8318181818181818,
          "recall": 0.7546391752577319,
          "f1-score": 0.7913513513513514,
          "support": 485.0
        },
        "6": {
          "precision": 0.8031496062992126,
          "recall": 0.8095238095238095,
          "f1-score": 0.8063241106719368,
          "support": 504.0
        },
        "accuracy": 0.9077552986512524,
        "macro avg": {
          "precision": 0.8983163867949818,
          "recall": 0.8971600248682952,
          "f1-score": 0.8974084101663433,
          "support": 4152.0
        },
        "weighted avg": {
          "precision": 0.9072098517723195,
          "recall": 0.9077552986512524,
          "f1-score": 0.9072022378532902,
          "support": 4152.0
        }
      },
      "confusion_matrix": [
        [
          481,
          23,
          0,
          0,
          0,
          1,
          0
        ],
        [
          32,
          555,
          2,
          0,
          0,
          19,
          9
        ],
        [
          1,
          3,
          522,
          14,
          4,
          9,
          29
        ],
        [
          0,
          0,
          18,
          631,
          0,
          0,
          1
        ],
        [
          0,
          0,
          1,
          1,
          806,
          0,
          1
        ],
        [
          1,
          50,
          8,
          0,
          0,
          366,
          60
        ],
        [
          0,
          9,
          38,
          4,
          0,
          45,
          408
        ]
      ],
      "errors": 383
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
