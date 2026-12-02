# T2 case evidence

No causal or significance inference from this small sample.

## T2-r1-single

Stop: loop block limit reached: 3 unproductive tool batches

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 0.6670783114891877,
      "failure": null
    },
    {
      "id": "e002",
      "status": "interrupted",
      "value": null,
      "failure": "loop block limit reached: 3 unproductive tool batches"
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 19,
      "tokens": 131893
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796215214.5137641,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.6414983985517337,
    "per_class_recall": [
      0.76,
      0.5555555555555556,
      0.6160714285714286
    ]
  }
}
```

## T2-r1-multi

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 0.6489663516853849,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 0.6630833525093344,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.6610934471961664,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 19070
    },
    "executor": {
      "calls": 3,
      "tokens": 4124
    },
    "auditor": {
      "calls": 7,
      "tokens": 39795
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796215490.2967453,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796215552.6746616,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796215626.2529898,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.6271512525033652,
    "per_class_recall": [
      0.68,
      0.5925925925925926,
      0.6160714285714286
    ]
  }
}
```
