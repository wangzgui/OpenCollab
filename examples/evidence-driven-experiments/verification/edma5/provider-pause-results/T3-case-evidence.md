# T3 case evidence

No causal or significance inference from this small sample.

## T3-r1-single

Stop: budget exhausted before model call: conservative input reservation requires 12895 of 11679 remaining tokens, leaving no output headroom

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 0.8169955184413975,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 0.817317945688121,
      "failure": null
    }
  ],
  "failure_types": {
    "planning": 4,
    "budget_exhaustion": 1
  },
  "role_usage": {
    "single": {
      "calls": 28,
      "tokens": 188321
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796215745.467561,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796215788.1981285,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.5740135189502779,
    "per_class_recall": [
      0.9998306806637318,
      0.0851063829787234
    ],
    "average_precision": 0.2439341758418012,
    "minority_recall": 0.0851063829787234,
    "balanced_accuracy": 0.5424685318212276,
    "threshold_policy": "native predicted labels; no holdout threshold selection"
  }
}
```

## T3-r1-multi

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 0.8169955184413975,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 0.8167883724448991,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.8526480463430627,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 4,
      "tokens": 20277
    },
    "executor": {
      "calls": 3,
      "tokens": 3609
    },
    "auditor": {
      "calls": 8,
      "tokens": 39162
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796216000.1908793,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796216049.3702369,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796216097.1222305,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.6504379236012662,
    "per_class_recall": [
      0.999153403318659,
      0.19148936170212766
    ],
    "average_precision": 0.3345971454789759,
    "minority_recall": 0.19148936170212766,
    "balanced_accuracy": 0.5953213825103933,
    "threshold_policy": "native predicted labels; no holdout threshold selection"
  }
}
```
