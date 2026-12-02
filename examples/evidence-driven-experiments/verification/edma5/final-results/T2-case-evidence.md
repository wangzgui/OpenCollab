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

## T2-r2-multi

Stop: max_experiments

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
      "status": "accepted",
      "value": 0.6640328051204184,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.6640571084679846,
      "failure": null
    }
  ],
  "failure_types": {
    "evidence": 1
  },
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 19405
    },
    "executor": {
      "calls": 4,
      "tokens": 7225
    },
    "auditor": {
      "calls": 13,
      "tokens": 73602
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796220547.2668486,
      "type": "audit_completed",
      "verdict": "INSUFFICIENT_EVIDENCE"
    },
    {
      "attempt": 1,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796220592.260796,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796220644.4364617,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796220691.6373584,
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

## T2-r2-single

Stop: max_experiments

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
      "status": "accepted",
      "value": 0.6559882871061119,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.6197675841180373,
      "failure": null
    }
  ],
  "failure_types": {
    "planning": 2
  },
  "role_usage": {
    "single": {
      "calls": 19,
      "tokens": 119478
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796220792.4411643,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796220855.3225873,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796220957.2948072,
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

## T2-r3-multi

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
      "value": 0.6650277577770026,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.6730387624647444,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 18917
    },
    "executor": {
      "calls": 3,
      "tokens": 4028
    },
    "auditor": {
      "calls": 8,
      "tokens": 44078
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796222366.3823526,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796222412.1927276,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796222471.177238,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.5623787976729153,
    "per_class_recall": [
      0.6666666666666666,
      0.4074074074074074,
      0.6071428571428571
    ]
  }
}
```

## T2-r3-single

Stop: max_experiments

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
      "status": "accepted",
      "value": 0.6559882871061119,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 0.670120601238426,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 17,
      "tokens": 110840
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796222560.374213,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796222614.2285583,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796222660.6794271,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "macro_f1": 0.644903450459006,
    "per_class_recall": [
      0.6933333333333334,
      0.6296296296296297,
      0.6160714285714286
    ]
  }
}
```
