"""Explicit test doubles. None of these are production agents or sandbox evidence."""

import json
from pathlib import Path

import pandas as pd
from edma.data import ROW
from edma.execution.runner import Execution

SOURCE = (Path(__file__).parent / "fixtures" / "pipeline.py").read_text(encoding="utf-8")


class FixtureRunner:
    """Produces fixture evidence, does not run candidate code or provide isolation."""

    def __init__(self, fail_first=False):
        self.calls = []
        self.fail_first = fail_first

    def preflight(self):
        return "TEST_DOUBLE_NOT_A_SANDBOX"

    def run(self, *, source, card, card_id, task, prepared, directory, partition, **kwargs):
        self.calls.append((card_id, partition))
        directory.mkdir(parents=True)
        output = directory / "output"
        output.mkdir()
        ids = (
            prepared["ids"][partition]
            if partition != "external"
            else pd.read_csv(prepared["directory"] / "external.csv")[ROW].to_numpy()
        )
        prediction = prepared["y"].iloc[ids].to_numpy() if partition != "external" else [0] * len(ids)
        pd.DataFrame({ROW: ids, "prediction": prediction}).to_csv(output / "predictions.csv", index=False)
        (output / "model.joblib").write_bytes(b"TEST DOUBLE MODEL: never deserialize")
        (output / "execution.json").write_text(
            json.dumps(
                {
                    "card_id": card_id,
                    "split_id": prepared["protocol"]["id"],
                    "partition": partition,
                    "code_sha256": __import__("hashlib").sha256(source.encode()).hexdigest(),
                    "model": card["model"],
                    "parameters": card["parameters"],
                    "preprocessing": card["preprocessing"],
                    "features": card["features"] or prepared["features"],
                    "seed": task.seed,
                    "train_rows": len(prepared["ids"]["train"]),
                    "test_double": True,
                }
            )
        )
        for name in ("stdout.log", "stderr.log", "runner.json"):
            (directory / name).write_text("TEST DOUBLE" if name.endswith("log") else '{"test_double":true}')
        failed = self.fail_first and len(self.calls) == 1
        return Execution(directory, 1 if failed else 0, 0.001, False, "TEST_DOUBLE", True, True, {"test_double": True})


def make_card(index):
    return {
        "hypothesis": f"Test controlled model number {index}",
        "source": "data-profile.json",
        "model": ["dummy", "linear", "random_forest"][index % 3],
        "parameters": {},
        "preprocessing": {"numeric_imputation": "mean", "scaling": "standard", "polynomial_degree": 1},
        "features": [],
        "rationale": "Test fixture only; no real scientific conclusion",
        "parents": [] if index == 0 else [f"e{index:03d}"],
        "estimated_seconds": 1,
    }


class ScriptedModel:
    """Offline scripted transport used with the REAL OpenCollab Session/Workflow."""

    def __init__(self, mode="multi", audit_reject_first=False, no_plan=False, bad_first_candidate=False):
        self.mode, self.plan_count, self.audit_count = mode, 0, 0
        self.audit_reject_first, self.no_plan = audit_reject_first, no_plan
        self.calls = []
        self.single_phase = "plan"
        self.current = "e001"
        self.bad_first_candidate = bad_first_candidate
        self.executions = 0

    async def complete(self, messages, tools=None, **kwargs):
        from opencollab.adapters.llm.types import LLMResponse, Usage

        self.calls.append(messages)
        names = {tool["function"]["name"]: tool["function"] for tool in tools or []}

        def response(name, payload):
            if "verdict" in payload:
                payload.setdefault("issue", "implementation" if payload["verdict"] == "REJECT" else "none")
                refs = [ref for finding in payload["findings"] for ref in finding["evidence"]]
                suffixes = {
                    "code": "code.py",
                    "validation": "validation.json",
                    "execution": "execution.json",
                    "runner": "runner.json",
                }
                payload["reviewed_artifacts"] = {
                    name: max((ref for ref in refs if ref.endswith("." + suffix)), default="")
                    for name, suffix in suffixes.items()
                }
            return LLMResponse(
                tool_calls=[
                    {
                        "id": f"call-{len(self.calls)}",
                        "type": "function",
                        "function": {"name": name, "arguments": json.dumps(payload)},
                    }
                ],
                usage=Usage(64, 16),
                finish_reason="tool_calls",
            )

        if self.mode == "single":
            if self.single_phase == "plan":
                self.current = f"e{self.plan_count + 1:03d}"
                payload = make_card(self.plan_count)
                self.plan_count += 1
                self.single_phase = "run"
                return response("submit_plan", payload)
            if self.single_phase == "run":
                self.single_phase = "read_execution"
                return response("run_candidate", {"experiment_id": self.current, "attempt": 0, "source": SOURCE})
            if self.single_phase == "read_execution":
                self.single_phase = "read_runner"
                return response("read_evidence", {"artifact_id": f"{self.current}.a0.execution.json"})
            if self.single_phase == "read_runner":
                self.single_phase = "audit"
                return response("read_evidence", {"artifact_id": f"{self.current}.a0.runner.json"})
            self.single_phase = "plan"
            refs = [
                f"{self.current}.a0.{suffix}"
                for suffix in ("validation.json", "execution.json", "runner.json", "code.py")
            ]
            return response(
                "submit_audit",
                {
                    "verdict": "PASS",
                    "findings": [{"claim": "fixture check", "evidence": refs}],
                    "next_action": "continue",
                },
            )
        if "structured_output" in names:
            schema = names["structured_output"]["parameters"]
            if "hypothesis" in schema["properties"]:
                if self.no_plan:
                    return LLMResponse(content="No structured plan", usage=Usage(64, 16), finish_reason="stop")
                payload = make_card(self.plan_count)
                self.plan_count += 1
                return response("structured_output", payload)
            prompt = next(m["content"] for m in reversed(messages) if m["role"] == "user" and "{" in str(m["content"]))
            context = json.JSONDecoder().raw_decode(prompt[prompt.index("{") :])[0]
            refs = context["evidence_ids"]
            if not context["validation"]["passed"]:
                return response(
                    "structured_output",
                    {
                        "verdict": "REJECT",
                        "findings": [
                            {"claim": "Deterministic verification failed in this injected test case", "evidence": refs}
                        ],
                        "next_action": "Match the approved estimator class and retry once",
                    },
                )
            for suffix in ("execution.json", "runner.json"):
                evidence_id = next(r for r in reversed(refs) if r.endswith(suffix))
                if not any(m.get("role") == "tool" and evidence_id in str(m.get("content", "")) for m in messages):
                    return response("read_evidence", {"artifact_id": evidence_id})
            self.audit_count += 1
            verdict = "REJECT" if self.audit_reject_first and self.audit_count == 1 else "PASS"
            return response(
                "structured_output",
                {
                    "verdict": verdict,
                    "findings": [{"claim": "fixture evidence checked", "evidence": refs}],
                    "next_action": "controlled repair" if verdict == "REJECT" else "continue",
                },
            )
        if "run_candidate" in names:
            prompt = next(m["content"] for m in reversed(messages) if m["role"] == "user" and "{" in str(m["content"]))
            context = json.JSONDecoder().raw_decode(prompt[prompt.index("{") :])[0]
            source = (
                SOURCE.replace('card["model"]', '"linear"')
                if self.bad_first_candidate and self.executions == 0
                else SOURCE
            )
            self.executions += 1
            return response(
                "run_candidate",
                {"experiment_id": context["experiment_id"], "attempt": context["attempt"], "source": source},
            )
        return LLMResponse(content="finished", usage=Usage(64, 16), finish_reason="stop")

    def close(self):
        pass
