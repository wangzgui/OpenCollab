# T4 case evidence

No causal or significance inference from this small sample.

## T4-r1-single

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 10.42642071931725,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 10.306357189273658,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 14.810742559401026,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 17,
      "tokens": 103405
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796216231.6950712,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796216269.0912883,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796216308.1034944,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 9.067663767557217,
    "r2": 0.007711617882310562,
    "holdout_subgroup_mae": {
      "5": {
        "n": 156,
        "mae": 9.143993724509983
      },
      "9": {
        "n": 152,
        "mae": 2.1108333264962504
      },
      "14": {
        "n": 136,
        "mae": 7.721309227184112
      },
      "20": {
        "n": 134,
        "mae": 6.828192065653006
      },
      "26": {
        "n": 130,
        "mae": 8.362162849748634
      },
      "27": {
        "n": 129,
        "mae": 5.897772124570313
      },
      "30": {
        "n": 126,
        "mae": 14.931746586432457
      },
      "31": {
        "n": 130,
        "mae": 4.83145051544689
      },
      "40": {
        "n": 142,
        "mae": 10.44985271961216
      }
    }
  }
}
```

## T4-r1-multi

Stop: workflow_error:ProviderFailure

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "interrupted",
      "value": null,
      "failure": "workflow_error:ProviderFailure"
    }
  ],
  "failure_types": {
    "infrastructure": 1
  },
  "role_usage": {
    "planner": {
      "calls": 1,
      "tokens": 6062
    },
    "executor": {
      "calls": 1,
      "tokens": 1291
    },
    "auditor": {
      "calls": 1,
      "tokens": 9986
    }
  },
  "audit_decisions": [],
  "auxiliary_metrics": {}
}
```
