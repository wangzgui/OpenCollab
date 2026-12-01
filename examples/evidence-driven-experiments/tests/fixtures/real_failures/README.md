# Recorded real-model failures

These are exact GLM-4.5-Air outputs from real preliminary smoke runs on the
synthetic task, retained as negative regression inputs. They are not repaired
outputs or successful study results, and replaying them makes no API request.

- `invalid_parameter_card.json`: smoke-multi-001, first planner output; attempts
  to declare Controller-owned random_state/max_iter as tunable parameters.
- `prohibited_imports.py.txt`: smoke-multi-002, first Executor output; includes
  prohibited pandas/numpy imports despite a sklearn-only source contract.
- `undeclared_logistic_n_jobs.py.txt`: smoke-multi-003, first Executor output;
  overrides LogisticRegression's n_jobs default and must remain rejected.
- `descriptive_evidence_audit.json`: smoke-multi-004, Auditor uses explanatory
  sentences as evidence IDs; exact artifact references are required by the schema.

The original full run repositories, native traces and usage remain in local
private run archives. These small extracts contain no API credential or raw
competition data. They must never be used as fake successful LLM responses.
