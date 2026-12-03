# Recorded offline evidence

probe-001 contains the initial 12 native-schema scenarios. agent-run-counterexamples-001 contains the subsequent five managed-call controls. final-probe-002 reruns all 17 with explicit Workflow exception/event observations and retains its executed probe source. The final source and 18-test XML are authoritative for the final reproduced API comparison; earlier outputs remain visible rather than being overwritten.

All model responses and Usage(10,3) values in these probe directories come from the deterministic injected in-process Provider. They are not real GLM responses or paid token measurements. Native Session snapshots, journals, traces and terminal states are framework-produced.

historical-final contains newly extracted forensic summaries from original EDMA-5 evidence, read through the SDK's public snapshot/journal reader. Its reported historical tokens are real archived usage; no historical model was called again. Source and input digests identify repeated training without publishing datasets.

Empty advisory lock files and trace-directory ownership markers are excluded from publication. Snapshots, journals, event streams and nonempty results are retained. Original private run directories are untouched.

The upstream targeted command, run from the framework repository with its existing pinned environment, was:

```bash
python -m pytest -q tests/workflows/test_workflow_structured_output.py tests/workflows/test_workflow_structured_retry_cleanup.py tests/interfaces/test_sdk_workflow_agent_run.py tests/interfaces/test_sdk_run_control.py tests/interfaces/test_sdk_run_control_cleanup.py tests/workflows/test_role_failure_evidence.py tests/runtime/test_shaping.py tests/tools/test_loop_progress_regressions.py tests/tools/test_tool_loop_policy.py --junitxml=/tmp/upstream-targeted-tests.xml
```

It recorded 212 passed and two setup failures due missing Linux git. The historical independent node was tests/agents/test_session_snapshot_observation.py::test_factory_traced_snapshot_runs_workflows_with_independent_observation[False-authored]; that rerun passed. This does not turn the original failed run into a pass.
