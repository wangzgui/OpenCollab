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
