# Experiment report

Stop reason: `budget exhausted before model call: conservative input reservation requires 12895 of 11679 remaining tokens, leaving no output headroom`
Mode: `single`; metric: `roc_auc`
Complete task success: `True`; internal: `True`; external: `True`; submission: `True`

| Experiment | Status | Validation metric | Seconds |
|---|---|---:|---:|
| e001 | accepted | 0.8169955184413975 | 8.253 |
| e002 | accepted | 0.817317945688121 | 7.865 |

Selected experiment: `e002`

## Resources

```json
{
  "tokens": 188321,
  "token_ceiling": 200000,
  "conservative_cost_upper_estimate": 1.129926,
  "pricing": {
    "input_per_million": 2.0,
    "output_per_million": 6.0,
    "source": "https://docs.bigmodel.cn/cn/guide/start/pricing.md (2026-12-02; maximum published tier)",
    "currency": "CNY"
  },
  "wall_seconds": 270.024568143,
  "execution_seconds": 32.71998053499999,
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
    "metric": "roc_auc",
    "value": 0.8452889596587676,
    "partition": "holdout",
    "error_analysis": {
      "per_class": {
        "0": {
          "precision": 0.985645134368219,
          "recall": 0.9998306806637318,
          "f1-score": 0.9926872320753131,
          "support": 5906.0
        },
        "1": {
          "precision": 0.8888888888888888,
          "recall": 0.0851063829787234,
          "f1-score": 0.1553398058252427,
          "support": 94.0
        },
        "accuracy": 0.9855,
        "macro avg": {
          "precision": 0.937267011628554,
          "recall": 0.5424685318212276,
          "f1-score": 0.5740135189502779,
          "support": 6000.0
        },
        "weighted avg": {
          "precision": 0.9841292865223762,
          "recall": 0.9855,
          "f1-score": 0.979568789064062,
          "support": 6000.0
        }
      },
      "confusion_matrix": [
        [
          5905,
          1
        ],
        [
          86,
          8
        ]
      ],
      "errors": 87
    },
    "warnings": [
      "20 identical feature hashes cross evaluation boundaries: review repeated-entity semantics; not by itself proof of leakage",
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
    "metric": "roc_auc",
    "value": null,
    "partition": "external",
    "error_analysis": {},
    "warnings": [
      "20 identical feature hashes cross evaluation boundaries: review repeated-entity semantics; not by itself proof of leakage",
      "Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"
    ]
  },
  "submission": {
    "passed": true,
    "rows": 90954,
    "columns": [
      "id",
      "probability_0",
      "probability_1"
    ],
    "type": "probability"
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
