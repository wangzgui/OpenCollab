# Exploratory pilot comparison

| Metric | Single | Multi |
|---|---:|---:|
| mode | "single" | "multi" |
| application_success | true | false |
| valid_experiments | 1 | 0 |
| planned_experiments | 1 | 0 |
| best_validation_accuracy | 0.19484585741811175 | null |
| final_holdout_accuracy | 0.19484585741811175 | null |
| external_prediction_success | true | false |
| submission_success | true | false |
| input_tokens | 59300 | 20780 |
| output_tokens | 3034 | 110 |
| reasoning_tokens | null | null |
| cache_read_tokens | 30094 | 19568 |
| cache_creation_tokens | null | null |
| charged_or_reserved_tokens | 62334 | 20890 |
| model_calls | 9 | 4 |
| list_price_estimate_cny | 0.04545984 | 0.00432048 |
| actual_package_consumption | null | null |
| confirmed_cash_charge_cny | null | null |
| unreconciled_calls | 0 | 0 |
| wall_seconds | 132.01187201099947 | 15.354015113999594 |
| pipeline_fit_seconds | {"search": 0.10112074099924939, "final": 0.15166931499970815} | {"search": null, "final": null} |
| fit_time_scope | "Observed completed-worker measurements; failed/incomplete training time may be unknown" | "Observed completed-worker measurements; failed/incomplete training time may be unknown" |
| execution_seconds | 23.226572502000636 | 0.0 |
| repair_attempts | 0 | 0 |
| audit_rejections | 0 | 0 |
| llm_audit_rejections | 0 | 0 |
| controller_rejections | 0 | 0 |
| llm_audit_skips | 0 | 0 |
| repair_submissions | 0 | 0 |
| successful_repair_experiments | 0 | 0 |
| plan_rejections | 0 | 2 |
| failures | {} | {} |
| usage_by_stage | {"single": {"model_calls": 9, "charged_or_reserved_tokens": 62334}} | {"planner": {"model_calls": 4, "charged_or_reserved_tokens": 20890}} |
| stop_reason | "single_agent_stopped" | "planning_failure_limit" |
| provider_models | ["glm-4.5-air"] | ["glm-4.5-air"] |
| reproduction | "not run" | "not run" |

## Limitations

- One task, one run per group; no statistical significance or generalization claim
- Finished public competition may appear in pretraining data; contamination cannot be ruled out
- Session history, tool permissions and stage caps differ; not an isolated agent-count effect
- Provider model alias is not an immutable serving-revision identifier
- List-price estimates are not package deductions or cash invoices; null means unconfirmed
