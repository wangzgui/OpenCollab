# Exploratory pilot comparison

| Metric | Single | Multi |
|---|---:|---:|
| mode | "single" | "multi" |
| application_success | false | true |
| valid_experiments | 0 | 3 |
| planned_experiments | 2 | 3 |
| best_validation_accuracy | null | 0.8723506743737958 |
| final_holdout_accuracy | null | 0.8872832369942196 |
| external_prediction_success | false | true |
| submission_success | false | true |
| input_tokens | 103606 | 59561 |
| output_tokens | 2579 | 5084 |
| reasoning_tokens | null | null |
| cache_read_tokens | 49144 | 19835 |
| cache_creation_tokens | null | null |
| charged_or_reserved_tokens | 106185 | 64645 |
| model_calls | 11 | 16 |
| list_price_estimate_cny | 0.06611464000000002 | 0.0640344 |
| actual_package_consumption | null | null |
| confirmed_cash_charge_cny | null | null |
| unreconciled_calls | 0 | 0 |
| wall_seconds | 71.02055784500044 | 166.16061334799997 |
| pipeline_fit_seconds | {"search": 1.8758264429998235, "final": null} | {"search": 5.29660444900037, "final": 6.498832106000918} |
| fit_time_scope | "Observed completed-worker measurements; failed/incomplete training time may be unknown" | "Observed completed-worker measurements; failed/incomplete training time may be unknown" |
| execution_seconds | 18.692321197000638 | 67.33429657399938 |
| repair_attempts | 1 | 3 |
| audit_rejections | 3 | 3 |
| llm_audit_rejections | 1 | 0 |
| controller_rejections | 2 | 3 |
| llm_audit_skips | 2 | 3 |
| repair_submissions | 1 | 3 |
| successful_repair_experiments | 0 | 3 |
| plan_rejections | 1 | 0 |
| failures | {"REJECT": 1, "budget exhausted before model call: conservative input reservation requires 20088 of 13815 remaining tokens, leaving no output headroom": 1} | {} |
| usage_by_stage | {"single": {"model_calls": 11, "charged_or_reserved_tokens": 106185}} | {"planner": {"model_calls": 4, "charged_or_reserved_tokens": 18566}, "executor": {"model_calls": 6, "charged_or_reserved_tokens": 26081}, "auditor": {"model_calls": 6, "charged_or_reserved_tokens": 19998}} |
| stop_reason | "budget exhausted before model call: conservative input reservation requires 20088 of 13815 remaining tokens, leaving no output headroom" | "max_experiments" |
| provider_models | ["glm-4.5-air"] | ["glm-4.5-air"] |
| reproduction | "not run" | [{"experiment": "e003", "image_id": "sha256:58140d138a137e4605b5687dc2ba942a7f873c09af9e93bcc7dcca537824f7ae", "metric_matches": true, "original_metric": 0.8723506743737958, "source_sha256": "f240a1cdf814dcacb9f1d74dba206144eb974fca0b029efddeb5009a5033f294", "type": "deterministic_reproduction", "validation": {"checks": {"artifacts_complete": true, "class_domain": true, "code_identity": true, "declared_configuration": true, "execution_success": true, "finite_predictions": true, "pipeline_builder_policy": true, "prediction_shape": true, "row_alignment": true, "sandbox_verified": true, "split_disjoint": true, "valid_probabilities": true}, "error_analysis": {"confusion_matrix": [[453, 47, 1, 0, 0, 4, 0], [26, 538, 0, 0, 0, 39, 13], [0, 1, 484, 23, 4, 20, 50], [0, 0, 21, 620, 2, 1, 6], [0, 1, 0, 1, 807, 0, 0], [5, 65, 22, 0, 0, 326, 67], [0, 16, 47, 2, 0, 46, 394]], "errors": 530}, "metric": "accuracy", "partition": "validation", "passed": true, "value": 0.8723506743737958, "warnings": ["Static checks and runtime metadata cannot prove arbitrary Python semantics or absence of every leakage path"]}}] |

## Limitations

- One task, one run per group; no statistical significance or generalization claim
- Finished public competition may appear in pretraining data; contamination cannot be ruled out
- Session history, tool permissions and stage caps differ; not an isolated agent-count effect
- Provider model alias is not an immutable serving-revision identifier
- List-price estimates are not package deductions or cash invoices; null means unconfirmed
