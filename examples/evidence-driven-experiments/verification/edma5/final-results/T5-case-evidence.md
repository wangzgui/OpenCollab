# T5 case evidence

No causal or significance inference from this small sample.

## T5-r1-single

Stop: workflow_error:ProviderFailure

```json
{
  "experiment_path": [],
  "failure_types": {
    "infrastructure": 1
  },
  "role_usage": {
    "single": {
      "calls": 1,
      "tokens": 13262
    }
  },
  "audit_decisions": [],
  "auxiliary_metrics": {}
}
```

## T5-r1-multi

Stop: workflow_error:ProviderFailure

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 142.831058879907,
      "failure": null
    },
    {
      "id": "e002",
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
      "calls": 2,
      "tokens": 10508
    },
    "executor": {
      "calls": 2,
      "tokens": 2381
    },
    "auditor": {
      "calls": 4,
      "tokens": 23336
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796219198.9850504,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {}
}
```

## T5-r2-multi

Stop: planning_failure_limit

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 142.831058879907,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 142.81565542323074,
      "failure": null
    }
  ],
  "failure_types": {
    "planning": 2
  },
  "role_usage": {
    "planner": {
      "calls": 4,
      "tokens": 23987
    },
    "executor": {
      "calls": 3,
      "tokens": 5296
    },
    "auditor": {
      "calls": 9,
      "tokens": 41071
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221743.9907558,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796221787.7928467,
      "type": "audit_completed",
      "verdict": "REJECT"
    },
    {
      "attempt": 1,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796221816.324859,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 188.64538988218393,
    "r2": 0.24839950244921627,
    "holdout_subgroup_mae": {
      "0": {
        "n": 90,
        "mae": 84.0071122753243
      },
      "1": {
        "n": 90,
        "mae": 107.19745181148602
      },
      "2": {
        "n": 90,
        "mae": 127.71435364674294
      },
      "3": {
        "n": 89,
        "mae": 143.5650756992265
      },
      "4": {
        "n": 90,
        "mae": 153.65654046980106
      },
      "5": {
        "n": 91,
        "mae": 139.16964278585348
      },
      "6": {
        "n": 91,
        "mae": 70.74279225799339
      },
      "7": {
        "n": 91,
        "mae": 193.7795206097673
      },
      "8": {
        "n": 91,
        "mae": 344.5102383772099
      },
      "9": {
        "n": 91,
        "mae": 98.46322893908345
      },
      "10": {
        "n": 91,
        "mae": 76.20512767752399
      },
      "11": {
        "n": 91,
        "mae": 91.79897358079329
      },
      "12": {
        "n": 91,
        "mae": 112.27895560602269
      },
      "13": {
        "n": 91,
        "mae": 110.76291633238009
      },
      "14": {
        "n": 91,
        "mae": 108.91100199182968
      },
      "15": {
        "n": 91,
        "mae": 96.58505209393233
      },
      "16": {
        "n": 91,
        "mae": 152.7228098556497
      },
      "17": {
        "n": 91,
        "mae": 346.081560152946
      },
      "18": {
        "n": 91,
        "mae": 296.13756504358577
      },
      "19": {
        "n": 91,
        "mae": 147.52307708776993
      },
      "20": {
        "n": 91,
        "mae": 66.523094967747
      },
      "21": {
        "n": 91,
        "mae": 70.91105513947751
      },
      "22": {
        "n": 91,
        "mae": 121.4460291796933
      },
      "23": {
        "n": 91,
        "mae": 170.30318964395445
      }
    }
  }
}
```

## T5-r2-single

Stop: loop block limit reached: 3 unproductive tool batches

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 142.6261920010113,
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
      "calls": 22,
      "tokens": 154602
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796221928.846293,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 188.98918905566575,
    "r2": 0.24565747846609554,
    "holdout_subgroup_mae": {
      "0": {
        "n": 90,
        "mae": 82.33327226744927
      },
      "1": {
        "n": 90,
        "mae": 104.91686424578806
      },
      "2": {
        "n": 90,
        "mae": 125.30022961171406
      },
      "3": {
        "n": 89,
        "mae": 141.07074673609105
      },
      "4": {
        "n": 90,
        "mae": 151.18723604735942
      },
      "5": {
        "n": 91,
        "mae": 136.39057875135694
      },
      "6": {
        "n": 91,
        "mae": 69.08710863875643
      },
      "7": {
        "n": 91,
        "mae": 195.41634481393842
      },
      "8": {
        "n": 91,
        "mae": 346.3878026168062
      },
      "9": {
        "n": 91,
        "mae": 99.42832976777534
      },
      "10": {
        "n": 91,
        "mae": 75.84916765817415
      },
      "11": {
        "n": 91,
        "mae": 92.20242028863866
      },
      "12": {
        "n": 91,
        "mae": 112.58629221225159
      },
      "13": {
        "n": 91,
        "mae": 110.12841828214178
      },
      "14": {
        "n": 91,
        "mae": 109.39787695077074
      },
      "15": {
        "n": 91,
        "mae": 97.67701842893474
      },
      "16": {
        "n": 91,
        "mae": 153.6971077594703
      },
      "17": {
        "n": 91,
        "mae": 348.52833546160906
      },
      "18": {
        "n": 91,
        "mae": 298.1046935232323
      },
      "19": {
        "n": 91,
        "mae": 148.6679290153583
      },
      "20": {
        "n": 91,
        "mae": 67.94116685061182
      },
      "21": {
        "n": 91,
        "mae": 71.09304893527107
      },
      "22": {
        "n": 91,
        "mae": 120.23165952839058
      },
      "23": {
        "n": 91,
        "mae": 167.24881103515906
      }
    }
  }
}
```

## T5-r3-multi

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 139.60120024768253,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 141.19260521175562,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 141.67235061724003,
      "failure": null
    }
  ],
  "failure_types": {
    "evidence": 1
  },
  "role_usage": {
    "planner": {
      "calls": 3,
      "tokens": 16907
    },
    "executor": {
      "calls": 4,
      "tokens": 6106
    },
    "auditor": {
      "calls": 13,
      "tokens": 60588
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796223295.663536,
      "type": "audit_completed",
      "verdict": "INSUFFICIENT_EVIDENCE"
    },
    {
      "attempt": 1,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796223315.7059612,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796223355.6476712,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796223386.3983738,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 187.22112105895903,
    "r2": 0.25970579624695744,
    "holdout_subgroup_mae": {
      "0": {
        "n": 90,
        "mae": 77.49124388567192
      },
      "1": {
        "n": 90,
        "mae": 100.58217092579085
      },
      "2": {
        "n": 90,
        "mae": 121.4783137446711
      },
      "3": {
        "n": 89,
        "mae": 137.91474562560202
      },
      "4": {
        "n": 90,
        "mae": 148.3609050185555
      },
      "5": {
        "n": 91,
        "mae": 132.9538166208272
      },
      "6": {
        "n": 91,
        "mae": 67.866165527211
      },
      "7": {
        "n": 91,
        "mae": 197.8277588860624
      },
      "8": {
        "n": 91,
        "mae": 348.2629164280888
      },
      "9": {
        "n": 91,
        "mae": 102.23390818259999
      },
      "10": {
        "n": 91,
        "mae": 73.2564438863444
      },
      "11": {
        "n": 91,
        "mae": 90.86354990662747
      },
      "12": {
        "n": 91,
        "mae": 110.73071449783238
      },
      "13": {
        "n": 91,
        "mae": 108.44319958713581
      },
      "14": {
        "n": 91,
        "mae": 106.32123667941488
      },
      "15": {
        "n": 91,
        "mae": 96.38048075080694
      },
      "16": {
        "n": 91,
        "mae": 148.26626905176448
      },
      "17": {
        "n": 91,
        "mae": 344.88611369435915
      },
      "18": {
        "n": 91,
        "mae": 297.1382145713501
      },
      "19": {
        "n": 91,
        "mae": 150.16162715325083
      },
      "20": {
        "n": 91,
        "mae": 69.75213497594514
      },
      "21": {
        "n": 91,
        "mae": 69.96553082489807
      },
      "22": {
        "n": 91,
        "mae": 116.24897330861356
      },
      "23": {
        "n": 91,
        "mae": 163.18429071961629
      }
    }
  }
}
```

## T5-r3-single

Stop: max_experiments

```json
{
  "experiment_path": [
    {
      "id": "e001",
      "status": "accepted",
      "value": 142.6261920010113,
      "failure": null
    },
    {
      "id": "e002",
      "status": "accepted",
      "value": 81.74436231885325,
      "failure": null
    },
    {
      "id": "e003",
      "status": "accepted",
      "value": 81.27157870643583,
      "failure": null
    }
  ],
  "failure_types": {},
  "role_usage": {
    "single": {
      "calls": 17,
      "tokens": 118744
    }
  },
  "audit_decisions": [
    {
      "attempt": 0,
      "experiment": "e001",
      "origin": "llm",
      "time": 1796223460.5965443,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e002",
      "origin": "llm",
      "time": 1796223494.935799,
      "type": "audit_completed",
      "verdict": "PASS"
    },
    {
      "attempt": 0,
      "experiment": "e003",
      "origin": "llm",
      "time": 1796223535.4066463,
      "type": "audit_completed",
      "verdict": "PASS"
    }
  ],
  "auxiliary_metrics": {
    "rmse": 130.4242963874468,
    "r2": 0.6407376791581783,
    "holdout_subgroup_mae": {
      "0": {
        "n": 90,
        "mae": 29.514788727523324
      },
      "1": {
        "n": 90,
        "mae": 20.37338138761043
      },
      "2": {
        "n": 90,
        "mae": 17.65029046462193
      },
      "3": {
        "n": 89,
        "mae": 11.390032447700069
      },
      "4": {
        "n": 90,
        "mae": 10.597719905025556
      },
      "5": {
        "n": 91,
        "mae": 15.838491528499121
      },
      "6": {
        "n": 91,
        "mae": 40.47161401894441
      },
      "7": {
        "n": 91,
        "mae": 129.24781900185658
      },
      "8": {
        "n": 91,
        "mae": 209.1353488212608
      },
      "9": {
        "n": 91,
        "mae": 92.19423299152582
      },
      "10": {
        "n": 91,
        "mae": 58.708380169229706
      },
      "11": {
        "n": 91,
        "mae": 91.05781690425503
      },
      "12": {
        "n": 91,
        "mae": 137.12822740931892
      },
      "13": {
        "n": 91,
        "mae": 127.38818035111885
      },
      "14": {
        "n": 91,
        "mae": 103.20956126369614
      },
      "15": {
        "n": 91,
        "mae": 122.5555155754929
      },
      "16": {
        "n": 91,
        "mae": 154.80243974651341
      },
      "17": {
        "n": 91,
        "mae": 235.74740372413413
      },
      "18": {
        "n": 91,
        "mae": 203.6480363471556
      },
      "19": {
        "n": 91,
        "mae": 135.96853069523624
      },
      "20": {
        "n": 91,
        "mae": 87.83179248882215
      },
      "21": {
        "n": 91,
        "mae": 57.45518557439558
      },
      "22": {
        "n": 91,
        "mae": 45.62247710311558
      },
      "23": {
        "n": 91,
        "mae": 39.98425970647051
      }
    }
  }
}
```
