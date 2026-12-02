# T1 case evidence

No causal or significance inference from this small sample.

## T1-r1-single

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 387.50624943132505,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 375.16213378601554,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 828.1143986743032,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 17,
      "tokens": 90871
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796194161.4341953,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796194202.1908867,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796194238.3398488,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 565.325054093186,
    "r2": 0.8182001709083222
  }
}
```

## T1-r1-multi

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 387.27882284865206,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 370.58714482640397,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 371.85596108022537,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 20751
    },
    "executor": {
      "calls": 3,
      "tokens": 3869
    },
    "auditor": {
      "calls": 7,
      "tokens": 33525
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796214690.8976912,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796214732.9030645,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796214772.1240802,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 561.378042612766,
    "r2": 0.8207299050508838
  }
}
```

## T1-r2-multi

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 387.50624943132505,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 387.27882284865206,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 386.0753270890822,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 4,
      "tokens": 29265
    },
    "executor": {
      "calls": 3,
      "tokens": 3856
    },
    "auditor": {
      "calls": 9,
      "tokens": 46756
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796220122.4269538,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796220175.4101396,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796220255.5583243,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 577.231877385555,
    "r2": 0.8104614218813594
  }
}
```

## T1-r2-single

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 387.50624943132505,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 369.4808665672874,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 404.0061936307524,
      "failure": null
    }
  ],
  "failure_types": {
    "planning": 1
  },
  "role_usage": {
    "single": {
      "calls": 19,
      "tokens": 105102
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796220362.3992872,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796220396.581537,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796220466.3682141,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 558.787526092193,
    "r2": 0.8223805953168644
  }
}
```

## T1-r3-single

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 387.50624943132505,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 370.4883359929897,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 372.5979041192651,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 17,
      "tokens": 91205
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796222129.2649426,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796222162.5371385,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796222200.9454858,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 563.9371778117425,
    "r2": 0.8190917144573859
  }
}
```

## T1-r3-multi

Stop: planning_failure_limit

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 387.27882284865206,
      "failure": null
    }
  ],
  "failure_types": {
    "planning": 2
  },
  "role_usage": {
    "planner": {
      "calls": 8,
      "tokens": 53919
    },
    "executor": {
      "calls": 1,
      "tokens": 1187
    },
    "auditor": {
      "calls": 3,
      "tokens": 12859
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796222265.3140423,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 577.4665145867812,
    "r2": 0.8103073006623394
  }
}
```
