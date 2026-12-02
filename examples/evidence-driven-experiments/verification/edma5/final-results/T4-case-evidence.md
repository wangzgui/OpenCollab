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

## T4-r2-multi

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
      "value": 10.467667632333105,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 10.283155012609038,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "planner": {
      "calls": 4,
      "tokens": 27655
    },
    "executor": {
      "calls": 3,
      "tokens": 3845
    },
    "auditor": {
      "calls": 9,
      "tokens": 42190
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221369.535183,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796221417.403644,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796221473.086438,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 9.121271984525096,
    "r2": -0.004055923717289245,
    "holdout_subgroup_mae": {
      "5": {
        "n": 156,
        "mae": 9.018307486016184
      },
      "9": {
        "n": 152,
        "mae": 2.2646442661346216
      },
      "14": {
        "n": 136,
        "mae": 7.832284027442681
      },
      "20": {
        "n": 134,
        "mae": 7.360304462454748
      },
      "26": {
        "n": 130,
        "mae": 8.22763267107454
      },
      "27": {
        "n": 129,
        "mae": 6.417456034713103
      },
      "30": {
        "n": 126,
        "mae": 14.848682406952186
      },
      "31": {
        "n": 130,
        "mae": 4.64623574312608
      },
      "40": {
        "n": 142,
        "mae": 10.595398934856034
      }
    }
  }
}
```

## T4-r2-single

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
      "value": 15.715843530912098,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 15.818209933267541,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 16,
      "tokens": 99717
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221587.6445317,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796221633.6862593,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796221684.5374873,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 9.315169813487572,
    "r2": -0.04719761272106138,
    "holdout_subgroup_mae": {
      "5": {
        "n": 156,
        "mae": 9.240527848491954
      },
      "9": {
        "n": 152,
        "mae": 3.4916458980162437
      },
      "14": {
        "n": 136,
        "mae": 7.922981058204979
      },
      "20": {
        "n": 134,
        "mae": 6.786138347041537
      },
      "26": {
        "n": 130,
        "mae": 7.489245824726322
      },
      "27": {
        "n": 129,
        "mae": 5.946415335568058
      },
      "30": {
        "n": 126,
        "mae": 15.657654114050326
      },
      "31": {
        "n": 130,
        "mae": 4.833059580946067
      },
      "40": {
        "n": 142,
        "mae": 10.90541081077053
      }
    }
  }
}
```

## T4-r3-single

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
      "value": 10.272920752942172,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 14.98578377407034,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 20,
      "tokens": 124373
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796223026.5924633,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796223091.5519557,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796223126.524212,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 9.139283210100688,
    "r2": -0.008025136066065475,
    "holdout_subgroup_mae": {
      "5": {
        "n": 156,
        "mae": 9.444814626823415
      },
      "9": {
        "n": 152,
        "mae": 2.299823605189887
      },
      "14": {
        "n": 136,
        "mae": 7.817946586622518
      },
      "20": {
        "n": 134,
        "mae": 7.3932336343194045
      },
      "26": {
        "n": 130,
        "mae": 8.062752994945864
      },
      "27": {
        "n": 129,
        "mae": 7.389453955181083
      },
      "30": {
        "n": 126,
        "mae": 14.983166504333399
      },
      "31": {
        "n": 130,
        "mae": 4.613384259906294
      },
      "40": {
        "n": 142,
        "mae": 9.932063396195165
      }
    }
  }
}
```

## T4-r3-multi

Stop: planning_failure_limit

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
      "value": 10.264923422967545,
      "failure": null
    }
  ],
  "failure_types": {
    "planning": 2
  },
  "role_usage": {
    "planner": {
      "calls": 5,
      "tokens": 36329
    },
    "executor": {
      "calls": 2,
      "tokens": 2489
    },
    "auditor": {
      "calls": 6,
      "tokens": 26946
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796223167.8362176,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796223205.2687259,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 9.3478416336059,
    "r2": -0.05455633041929264,
    "holdout_subgroup_mae": {
      "5": {
        "n": 156,
        "mae": 9.175633829114295
      },
      "9": {
        "n": 152,
        "mae": 1.9679646805929345
      },
      "14": {
        "n": 136,
        "mae": 8.054946587777659
      },
      "20": {
        "n": 134,
        "mae": 6.979417751344214
      },
      "26": {
        "n": 130,
        "mae": 8.47496290662542
      },
      "27": {
        "n": 129,
        "mae": 6.719120051488365
      },
      "30": {
        "n": 126,
        "mae": 15.333786139971073
      },
      "31": {
        "n": 130,
        "mae": 5.185093593824945
      },
      "40": {
        "n": 142,
        "mae": 10.959754591925293
      }
    }
  }
}
```
