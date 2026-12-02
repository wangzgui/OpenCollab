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

## T3-r2-multi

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
      "value": 0.8174782586767154,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.8169144613123329,
      "failure": null
    }
  ],
  "failure_types": {
    "evidence": 1
  },
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 14329
    },
    "executor": {
      "calls": 4,
      "tokens": 6244
    },
    "auditor": {
      "calls": 14,
      "tokens": 68359
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221019.761894,
      "type": "audit_completed",
      "verdict": "INSUFFICIENT_EVIDENCE"
    },
    {
      "attempt": 1,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221051.2937324,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796221086.8222196,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796221121.447799,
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
    "average_precision": 0.24336860965673257,
    "minority_recall": 0.0851063829787234,
    "balanced_accuracy": 0.5424685318212276,
    "threshold_policy": "native predicted labels; no holdout threshold selection"
  }
}
```

## T3-r2-single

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
      "value": 0.9056774214466357,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.9020361550821019,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 16,
      "tokens": 108573
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221205.8133247,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796221256.9852688,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796221296.36621,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.6725894736842105,
    "per_class_recall": [
      0.9984761259735861,
      0.23404255319148937
    ],
    "average_precision": 0.3750762919052617,
    "minority_recall": 0.23404255319148937,
    "balanced_accuracy": 0.6162593395825378,
    "threshold_policy": "native predicted labels; no holdout threshold selection"
  }
}
```

## T3-r3-single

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
      "value": 0.9020361550821019,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.8978689180134158,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 16,
      "tokens": 109083
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796222730.0176706,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796222768.3867567,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796222806.5931497,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.6616636391687063,
    "per_class_recall": [
      0.9971215712834406,
      0.23404255319148937
    ],
    "average_precision": 0.37811313135560304,
    "minority_recall": 0.23404255319148937,
    "balanced_accuracy": 0.615582062237465,
    "threshold_policy": "native predicted labels; no holdout threshold selection"
  }
}
```

## T3-r3-multi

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
      "value": 0.8465435438897335,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.8991045889142667,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 14368
    },
    "executor": {
      "calls": 3,
      "tokens": 3568
    },
    "auditor": {
      "calls": 9,
      "tokens": 43222
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796222865.7390728,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796222896.709051,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796222933.97639,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.4960524105493029,
    "per_class_recall": [
      1.0,
      0.0
    ],
    "average_precision": 0.3665971092488538,
    "minority_recall": 0.0,
    "balanced_accuracy": 0.5,
    "threshold_policy": "native predicted labels; no holdout threshold selection"
  }
}
```
