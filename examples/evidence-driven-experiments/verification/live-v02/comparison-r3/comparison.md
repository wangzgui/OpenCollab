# Exploratory pilot comparison

| Metric | Single | Multi |
|---|---:|---:|
| mode | "single" | "multi" |
| application_success | true | true |
| valid_experiments | 3 | 1 |
| planned_experiments | 3 | 2 |
| best_validation_accuracy | 0.8947495183044316 | 0.6110308285163777 |
| final_holdout_accuracy | 0.9077552986512524 | 0.6223506743737958 |
| external_prediction_success | true | true |
| submission_success | true | true |
| input_tokens | 91447 | 110335 |
| output_tokens | 2948 | 2898 |
| reasoning_tokens | null | null |
| cache_read_tokens | 48574 | 81435 |
| cache_creation_tokens | null | null |
| charged_or_reserved_tokens | 94395 | 113233 |
| model_calls | 14 | 18 |
| list_price_estimate_cny | 0.05879424 | 0.05133359999999999 |
| actual_package_consumption | null | null |
| confirmed_cash_charge_cny | null | null |
| unreconciled_calls | 0 | 0 |
| wall_seconds | 152.45876139999928 | 127.33819696400042 |
| pipeline_fit_seconds | {"search": 5.374281508000422, "final": 6.593185297999298} | {"search": 0.19204424700001255, "final": 0.3424195369998415} |
| fit_time_scope | "Observed completed-worker measurements; failed/incomplete training time may be unknown" | "Observed completed-worker measurements; failed/incomplete training time may be unknown" |
| execution_seconds | 53.7576081369989 | 23.597559725000792 |
| repair_attempts | 0 | 1 |
| audit_rejections | 0 | 2 |
| llm_audit_rejections | 0 | 0 |
| controller_rejections | 0 | 2 |
| llm_audit_skips | 0 | 2 |
| repair_submissions | 0 | 1 |
| successful_repair_experiments | 0 | 0 |
| plan_rejections | 0 | 2 |
| failures | {} | {"REJECT": 1} |
| usage_by_stage | {"single": {"model_calls": 14, "charged_or_reserved_tokens": 94395}} | {"planner": {"model_calls": 13, "charged_or_reserved_tokens": 96838}, "executor": {"model_calls": 3, "charged_or_reserved_tokens": 4472}, "auditor": {"model_calls": 2, "charged_or_reserved_tokens": 11923}} |
| stop_reason | "max_experiments" | "planning_failure_limit" |
| provider_models | ["glm-4.5-air"] | ["glm-4.5-air"] |
| reproduction | [{"experiment": "e003", "image_id": "sha256:3e60a5b072a59caef860cc83f8accc42c3bcaab65beaa534bd1fd2ac804fe58a", "metric_matches": true, "original_metric": 0.8947495183044316, "source_sha256": "d70ff508f679b64276c74b9ad0e135987bbd40bdffd509330fd6b68ff643d8bc", "type": "deterministic_reproduction", "validation": {"checks": {"artifacts_complete": true, "class_domain": true, "code_identity": true, "declared_configuration": true, "execution_success": true, "finite_predictions": true, "pipeline_builder_policy": true, "prediction_shape": true, "row_alignment": true, "sandbox_verified": true, "split_disjoint": true, "valid_probabilities": true}, "error_analysis": {"confusion_matrix": [[464, 37, 1, 0, 0, 3, 0], [27, 551, 1, 0, 0, 28, 9], [0, 0, 492, 26, 3, 16, 45], [0, 0, 17, 623, 0, 3, 7], [0, 1, 0, 1, 806, 1, 0], [4, 46, 17, 0, 0, 372, 46], [0, 9, 38, 1, 0, 50, 407]], "errors": 437, "highest_observed_subgroup_errors": [{"error": 0.1935483870967742, "feature": "MTRANS", "level": "Walking", "n": 93}, {"error": 0.16379310344827586, "feature": "CALC", "level": "Frequently", "n": 116}, {"error": 0.15922619047619047, "feature": "MTRANS", "level": "Automobile", "n": 672}, {"error": 0.14825581395348839, "feature": "FAVC", "level": "no", "n": 344}, {"error": 0.1450827653359299, "feature": "CALC", "level": "no", "n": 1027}], "per_class": {"0": {"f1-score": 0.928, "precision": 0.9373737373737374, "recall": 0.9188118811881189, "support": 505.0}, "1": {"f1-score": 0.8746031746031746, "precision": 0.8555900621118012, "recall": 0.8944805194805194, "support": 616.0}, "2": {"f1-score": 0.8571428571428571, "precision": 0.8692579505300353, "recall": 0.845360824742268, "support": 582.0}, "3": {"f1-score": 0.9577248270561107, "precision": 0.956989247311828, "recall": 0.9584615384615385, "support": 650.0}, "4": {"f1-score": 0.9962917181705809, "precision": 0.9962917181705809, "recall": 0.9962917181705809, "support": 809.0}, "5": {"f1-score": 0.7766179540709812, "precision": 0.7864693446088795, "recall": 0.7670103092783506, "support": 485.0}, "6": {"f1-score": 0.7988223748773308, "precision": 0.791828793774319, "recall": 0.805940594059406, "support": 505.0}, "accuracy": 0.8947495183044316, "macro avg": {"f1-score": 0.884171843703005, "precision": 0.8848286934115973, "recall": 0.8837653407686832, "support": 4152.0}, "weighted avg": {"f1-score": 0.8947107040068999, "precision": 0.8949131807772431, "recall": 0.8947495183044316, "support": 4152.0}}}, "metric": "accuracy", "partition": "validation", "passed": true, "value": 0.8947495183044316, "warnings": ["Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"]}}] | [{"experiment": "e001", "image_id": "sha256:3e60a5b072a59caef860cc83f8accc42c3bcaab65beaa534bd1fd2ac804fe58a", "metric_matches": true, "original_metric": 0.6110308285163777, "source_sha256": "d70ff508f679b64276c74b9ad0e135987bbd40bdffd509330fd6b68ff643d8bc", "type": "deterministic_reproduction", "validation": {"checks": {"artifacts_complete": true, "class_domain": true, "code_identity": true, "declared_configuration": true, "execution_success": true, "finite_predictions": true, "pipeline_builder_policy": true, "prediction_shape": true, "row_alignment": true, "sandbox_verified": true, "split_disjoint": true, "valid_probabilities": true}, "error_analysis": {"confusion_matrix": [[399, 104, 1, 0, 0, 0, 1], [143, 353, 1, 0, 0, 109, 10], [0, 2, 211, 32, 122, 20, 195], [0, 0, 47, 317, 280, 0, 6], [0, 1, 33, 2, 773, 0, 0], [8, 122, 48, 1, 0, 209, 97], [1, 32, 105, 11, 0, 81, 275]], "errors": 1615, "highest_observed_subgroup_errors": [{"error": 0.5, "feature": "CAEC", "level": "Always", "n": 98}, {"error": 0.4771844660194175, "feature": "Gender", "level": "Male", "n": 2060}, {"error": 0.47470238095238093, "feature": "MTRANS", "level": "Automobile", "n": 672}, {"error": 0.46099290780141844, "feature": "SCC", "level": "yes", "n": 141}, {"error": 0.45861733203505356, "feature": "CALC", "level": "no", "n": 1027}], "per_class": {"0": {"f1-score": 0.7556818181818182, "precision": 0.7241379310344828, "recall": 0.7900990099009901, "support": 505.0}, "1": {"f1-score": 0.5739837398373984, "precision": 0.5749185667752443, "recall": 0.573051948051948, "support": 616.0}, "2": {"f1-score": 0.41050583657587547, "precision": 0.4730941704035874, "recall": 0.36254295532646047, "support": 582.0}, "3": {"f1-score": 0.6258637709772952, "precision": 0.8732782369146006, "recall": 0.4876923076923077, "support": 650.0}, "4": {"f1-score": 0.7792338709677419, "precision": 0.6578723404255319, "recall": 0.9555006180469716, "support": 809.0}, "5": {"f1-score": 0.46238938053097345, "precision": 0.4988066825775656, "recall": 0.4309278350515464, "support": 485.0}, "6": {"f1-score": 0.5050505050505051, "precision": 0.4708904109589041, "recall": 0.5445544554455446, "support": 505.0}, "accuracy": 0.6110308285163777, "macro avg": {"f1-score": 0.5875298460173725, "precision": 0.6104283341557023, "recall": 0.5920527327879671, "support": 4152.0}, "weighted avg": {"f1-score": 0.5998624051457099, "precision": 0.6201230191387196, "recall": 0.6110308285163777, "support": 4152.0}}}, "metric": "accuracy", "partition": "validation", "passed": true, "value": 0.6110308285163777, "warnings": ["Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"]}}] |

## Limitations

- One task, one run per group; no statistical significance or generalization claim
- Finished public competition may appear in pretraining data; contamination cannot be ruled out
- Session history, tool permissions and stage caps differ; not an isolated agent-count effect
- Provider model alias is not an immutable serving-revision identifier
- List-price estimates are not package deductions or cash invoices; null means unconfirmed
