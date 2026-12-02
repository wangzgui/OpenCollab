from __future__ import annotations

import asyncio
import json
import threading
import time

from .audit import verify_audit
from .budget import Budget, BudgetStop
from .contracts import canonical, file_hash, model_parameter_contract, proposal_key, validate_card
from .data import prepare
from .experiments import analyze
from .reporting import write_report
from .validation import validate


class Controller:
    def __init__(self, task, repository, runner, pricing):
        self.task, self.repo, self.runner = task, repository, runner
        self.budget = Budget(task.limits, pricing)
        self.prepared = None
        self.history = []
        self.seen = set()
        self.current = None
        self.attempt = 0
        self.current_evidence = set()
        self.audit_reads = set()
        self.last_validation = None
        self.failures = 0
        self.final = None
        self.plan_rejections = []
        self.last_controller_decision = None
        self.request_input_estimate = 0
        self.recoveries = 0
        self.opening_tokens = 0
        self.cost_samples = []

    def initialize(self):
        if self.task.audit_policy != "required" and self.task.mode != "multi":
            raise ValueError("auditor ablation is available for multi mode")
        self.prepared = prepare(self.task, self.repo.root / "private-data")
        self.repo.publish("task.json", self.task.public())
        self.repo.publish("data-profile.json", self.prepared["profile"])
        # Split identities and final labels remain controller-private.
        self.repo._atomic(self.repo.root / "private-data" / "protocol.json", self.prepared["protocol"])
        self.repo.publish(
            "data-manifest.json",
            {path.name: file_hash(path) for path in self.prepared["directory"].iterdir() if path.is_file()},
        )
        self.repo.event("initialized", split_id=self.prepared["protocol"]["id"], mode=self.task.mode)

    def planning_context(self):
        profile = self.prepared["profile"]
        compact_profile = {
            key: value
            for key, value in profile.items()
            if key
            not in {
                "columns",
                "train_validation_shift",
                "external_test_shift",
                "high_correlations",
                "feature_target_associations",
            }
        }
        compact_profile["column_names"] = self.prepared["features"]
        compact_profile["column_summaries"] = {
            name: {
                key: value
                for key, value in record.items()
                if key in {"dtype", "missing", "unique", "outliers_iqr", "mean", "std"}
            }
            for name, record in list(profile["columns"].items())[:40]
        }
        compact_profile["column_summary_truncated"] = len(profile["columns"]) > 40
        for field in ("train_validation_shift", "external_test_shift"):
            if field in profile:
                ranked = sorted(
                    profile[field].items(),
                    key=lambda item: max(
                        (abs(value) for value in item[1].values() if isinstance(value, (int, float))), default=0
                    ),
                    reverse=True,
                )
                compact_profile[field] = dict(ranked[:10])
        compact_profile["high_correlations"] = profile["high_correlations"][:20]
        compact_profile["warnings"] = profile["warnings"][:20]
        compact_profile["feature_target_associations"] = dict(list(profile["feature_target_associations"].items())[:30])
        history = [
            {key: row.get(key) for key in ("id", "status", "value", "failure", "error_analysis")}
            for row in self.history[-10:]
        ]
        return {
            "task": self.task.public(),
            "model_parameter_contract": model_parameter_contract(self.task.kind),
            "controller_fixed_parameters": {
                "random_state": self.task.seed,
                "tree_n_jobs": 1,
                "logistic_max_iter": 1000,
                "instruction": "Do not include these in card.parameters; only whitelist entries are tunable",
            },
            "recent_plan_rejections": self.plan_rejections[-3:],
            "data_profile": compact_profile,
            "history": history,
            "analysis": {"best": analyze(self.history, self.task.metric)["best"]},
            "memory": self.memory_snapshot(),
            "available_evidence": [
                "task.json",
                "data-profile.json",
                *[
                    identity
                    for identity in self.repo.registry
                    if any(identity.startswith(row["id"] + ".") for row in self.history)
                    and identity.endswith((".json", ".py", ".log"))
                ],
            ],
            "remaining_seconds": self.budget.remaining_seconds(),
            "remaining_experiments": self.task.limits.max_experiments - len(self.history),
        }

    def memory_snapshot(self):
        return {
            "goal": self.task.description,
            "constraints": {key: value for key, value in self.task.public().items() if key != "description"},
            "metric": self.task.metric,
            "kind": self.task.kind,
            "best": analyze(self.history, self.task.metric)["best"],
            "active": {
                "id": self.current["id"],
                "card": self.current["card"],
                "attempt": self.attempt,
                "evidence_feedback": self.current.get("evidence_feedback"),
                "repair_feedback": self.current.get("repair_feedback"),
                "artifact_ids": sorted(self.current_evidence),
            }
            if self.current and self.current["status"] == "planned"
            else None,
            "rejected_plans": self.plan_rejections[-3:],
            "experiments": [
                {
                    "id": row["id"],
                    "hypothesis": row["card"]["hypothesis"],
                    "status": row["status"],
                    "model": row["card"]["model"],
                    "parameters": row["card"]["parameters"],
                    "features": row["card"]["features"],
                    "preprocessing": row["card"]["preprocessing"],
                    "transforms": row["card"].get("transforms", []),
                    "value": row.get("value"),
                    "failure": row.get("failure"),
                    "failure_details": row.get("failure_details", [])[:3],
                    "parents": row["parents"],
                    "evidence": f"{row['id']}.analysis.json",
                }
                for row in self.history
            ],
            "remaining_tokens": self.budget.token_ceiling - self.budget.tokens,
            "remaining_seconds": round(self.budget.remaining_seconds(), 2),
        }

    def record_plan_rejection(self, card, error):
        feedback = {"proposal": card, "reason": str(error)[:500]}
        self.repo.event("failure", failure_type="planning", reason=feedback["reason"])
        self.plan_rejections.append(feedback)
        self.repo.publish(f"plan-rejection-{len(self.plan_rejections):03d}.json", feedback)
        self.repo.event("plan_rejected", reason=feedback["reason"])

    def admit_experiment(self, seconds=1):
        limits = self.task.limits
        reserves = {
            "planning": 1024,
            "implementation": 1024,
            "audit": min(4096, limits.stage_tokens),
            "recovery": 1024 if limits.repair_attempts or limits.evidence_repairs else 0,
        }
        expected = max(int(max(self.cost_samples[-2:], default=0) * 1.5), sum(reserves.values()))
        remaining = self.budget.token_ceiling - self.budget.tokens
        final_time = max(1, max((r.get("seconds", 0) for r in self.history), default=seconds))
        final_time *= 2 if self.task.test_csv else 1
        required_time = max(seconds, 1) + final_time
        admitted = remaining >= expected and self.budget.remaining_seconds() > required_time
        self.repo.event(
            "experiment_admission",
            remaining_tokens=remaining,
            expected_tokens=expected,
            reservation=reserves,
            required_seconds=required_time,
            admitted=admitted,
        )
        if not admitted:
            raise BudgetStop("insufficient_completion_reserve")

    def accept_plan(self, card):
        self.budget.check()
        if self.current is not None:
            raise ValueError("an experiment is already active")
        if len(self.history) >= self.task.limits.max_experiments or self.failures >= self.task.limits.max_failures:
            raise BudgetStop("experiment_or_failure_limit")
        validate_card(card, self.prepared["features"], {row["id"] for row in self.history}, self.task.kind)
        for recipe in card.get("transforms", []):
            if recipe["op"] not in {"frequency", "missing"}:
                import pandas as pd

                for column in recipe["inputs"]:
                    dtype = self.prepared["profile"]["columns"][column]["dtype"]
                    if not pd.api.types.is_numeric_dtype(pd.api.types.pandas_dtype(dtype)):
                        raise ValueError(
                            f"transforms.inputs: {column} is {dtype}; use numeric sources for {recipe['op']}"
                        )
        if card["source"] not in self.planning_context()["available_evidence"]:
            raise ValueError("hypothesis source must reference published planning evidence")
        key = proposal_key({**card, "features": card["features"] or self.prepared["features"]})
        if key in self.seen:
            raise ValueError("duplicate model/features/parameters already attempted")
        if card["estimated_seconds"] > min(self.budget.remaining_seconds(), self.task.limits.execution_seconds):
            raise ValueError("candidate does not fit execution/time budget")
        self.admit_experiment(card["estimated_seconds"])
        self.opening_tokens = self.budget.tokens
        identity = f"e{len(self.history) + 1:03d}"
        card = json.loads(canonical(card))
        self.repo.publish(f"{identity}.card.json", card)
        self.seen.add(key)
        self.current = {"id": identity, "card": card, "parents": card["parents"], "status": "planned", "attempts": []}
        self.attempt, self.last_validation = 0, None
        self.current_evidence = {"task.json", "data-profile.json", f"{identity}.card.json"}
        self.current_evidence.add(card["source"])
        self.current_evidence.update(f"{parent}.analysis.json" for parent in card["parents"])
        self.current_evidence.update(f"{parent}.card.json" for parent in card["parents"])
        self.audit_reads = set()
        self.repo.event("experiment_planned", experiment=identity, proposal=key, parents=card["parents"])
        return identity

    async def _execute(self, source, partition, directory, prepared=None):
        cancel = threading.Event()

        async def invoke():
            execution_left = self.task.limits.execution_seconds
            if partition == "validation":
                execution_left -= time.monotonic() - self.attempt_started
            if execution_left <= 0:
                raise BudgetStop("experiment_execution_time_limit")
            return await asyncio.to_thread(
                self.runner.run,
                source=source,
                card=self.current["card"],
                card_id=self.current["id"],
                task=self.task,
                prepared=prepared or self.prepared,
                directory=directory,
                partition=partition,
                timeout=max(0.1, min(self.budget.remaining_seconds(), execution_left)),
                cancel_event=cancel,
            )

        async def bounded_infrastructure():
            from .execution.runner import SandboxUnavailable

            for recovery in range(self.task.limits.infrastructure_retries + 1):
                try:
                    return await invoke()
                except SandboxUnavailable:
                    if (
                        directory.exists()
                        or recovery >= self.task.limits.infrastructure_retries
                        or self.recoveries >= self.task.limits.global_recoveries
                    ):
                        raise
                    self.recoveries += 1
                    self.repo.event(
                        "recovery",
                        action="retry_preflight",
                        failure_type="infrastructure",
                        experiment=self.current["id"],
                        attempt=self.attempt,
                    )
                    self.budget.check_time()
                    await asyncio.sleep(0.2)

        pending = asyncio.create_task(bounded_infrastructure())
        try:
            return await asyncio.shield(pending)
        except asyncio.CancelledError:
            cancel.set()
            try:
                await asyncio.shield(pending)
            finally:
                raise

    async def execute(self, source):
        self.budget.check()
        if self.current is None or self.last_validation is not None:
            raise ValueError("no experiment awaiting execution")
        if self.attempt > self.task.limits.repair_attempts:
            raise ValueError("repair limit reached")
        audit_reserve = max(min(4096, self.task.limits.stage_tokens), 3 * self.request_input_estimate + 1024)
        if self.budget.token_ceiling - self.budget.tokens < audit_reserve:
            raise BudgetStop("audit_reserve_required_before_training")
        identity = self.current["id"]
        prefix = f"{identity}.a{self.attempt}"
        code_path = self.repo.root / f"{prefix}.candidate.py"
        code_path.write_text(source, encoding="utf-8")
        self.repo.publish(f"{prefix}.code.py", source=code_path)
        self.current_evidence.add(f"{prefix}.code.py")
        directory = self.repo.root / "executions" / prefix
        self.attempt_started = time.monotonic()
        from .execution.runner import SandboxUnavailable

        try:
            execution = await self._execute(source, "validation", directory)
            if not execution.cleanup_complete or not execution.sandbox_verified:
                raise SandboxUnavailable("execution isolation or cleanup unverified")
            self.budget.execution_seconds += execution.seconds
            verification = validate(
                execution=execution,
                card=self.current["card"],
                card_id=identity,
                source_path=code_path,
                prepared=self.prepared,
                task=self.task,
            )
            folds = self.prepared["protocol"].get("folds", [])
            if folds and verification["passed"]:
                import numpy as np

                scores = [verification["value"]]
                for index, split in enumerate(folds[1:], 1):
                    self.budget.check_time()
                    fold = {
                        **self.prepared,
                        "fold": index,
                        "ids": {**self.prepared["ids"], **{k: np.asarray(v) for k, v in split.items()}},
                    }
                    folder = directory.with_name(f"{prefix}.fold-{index}")
                    run = await self._execute(source, "validation", folder, fold)
                    self.budget.execution_seconds += run.seconds
                    self.current["seconds"] = self.current.get("seconds", 0) + run.seconds
                    checked = validate(
                        execution=run,
                        card=self.current["card"],
                        card_id=identity,
                        source_path=code_path,
                        prepared=fold,
                        task=self.task,
                    )
                    evidence_id = f"{prefix}.fold-{index}.json"
                    self.repo.publish(evidence_id, checked)
                    self.current_evidence.add(evidence_id)
                    for name in ("predictions.csv", "execution.json", "model.joblib"):
                        path = folder / "output" / name
                        if path.is_file() and not path.is_symlink():
                            artifact_id = f"{prefix}.fold-{index}.{name}"
                            self.repo.publish(artifact_id, source=path)
                            self.current_evidence.add(artifact_id)
                    for name in ("runner.json", "stdout.log", "stderr.log"):
                        path = folder / name
                        if path.is_file():
                            artifact_id = f"{prefix}.fold-{index}.{name}"
                            self.repo.publish(artifact_id, source=path)
                            self.current_evidence.add(artifact_id)
                    if not checked["passed"]:
                        verification.update(passed=False, value=None)
                        verification["warnings"].append(f"failed fold {index}: {checked['warnings']}")
                        break
                    scores.append(checked["value"])
                verification["fold_values"] = scores
                if verification["passed"]:
                    verification["value"] = float(np.mean(scores))
                    verification["aggregation"] = "unweighted mean of independently fitted fold metrics"
            for name in ("predictions.csv", "execution.json", "model.joblib"):
                path = directory / "output" / name
                if path.is_file() and not path.is_symlink():
                    self.repo.publish(f"{prefix}.{name}", source=path)
                    self.current_evidence.add(f"{prefix}.{name}")
            for name in ("runner.json", "stdout.log", "stderr.log"):
                path = directory / name
                if path.is_file() and path.stat().st_size <= self.task.limits.max_output_bytes:
                    self.repo.publish(f"{prefix}.{name}", source=path)
                    self.current_evidence.add(f"{prefix}.{name}")
            self.current["seconds"] = self.current.get("seconds", 0) + execution.seconds
        except BudgetStop:
            raise
        except SandboxUnavailable as exc:
            self.repo.event("infrastructure_stop", experiment=identity, attempt=self.attempt, reason=str(exc)[:200])
            raise
        except asyncio.CancelledError:
            self.repo.event("execution_cancelled", experiment=identity, attempt=self.attempt)
            raise
        except Exception as exc:
            verification = {
                "failure_type": "contract" if isinstance(exc, (ValueError, SyntaxError)) else "execution",
                "passed": False,
                "checks": {"execution_success": False},
                "value": None,
                "metric": self.task.metric,
                "error_analysis": {},
                "warnings": [f"{type(exc).__name__}: {str(exc)[:500]}"],
            }
        if verification["passed"]:
            import pandas as pd

            current_predictions = pd.read_csv(directory / "output/predictions.csv").set_index("__edma_row_id")[
                "prediction"
            ]
            error_pairs = []
            labels = self.prepared["y"].iloc[self.prepared["ids"]["validation"]].to_numpy()
            for previous in self.history:
                if previous["status"] != "accepted":
                    continue
                prior_id = previous["attempts"][-1]["code"].removesuffix(".code.py") + ".predictions.csv"
                prior = pd.read_csv(self.repo.resolve(prior_id)).set_index("__edma_row_id")["prediction"]
                if prior.index.equals(current_predictions.index):
                    if self.task.kind == "classification":
                        old_errors = prior.to_numpy() != labels
                        new_errors = current_predictions.to_numpy() != labels
                        error_pairs.append(
                            {
                                "reference": previous["id"],
                                "scope": "shared validation partition",
                                "both_wrong": int((old_errors & new_errors).sum()),
                                "old_wrong_new_correct": int((old_errors & ~new_errors).sum()),
                                "old_correct_new_wrong": int((~old_errors & new_errors).sum()),
                            }
                        )
                    else:
                        old = prior.to_numpy() - labels
                        new = current_predictions.to_numpy() - labels
                        import numpy as np

                        correlation = float(np.corrcoef(old, new)[0, 1]) if np.std(old) and np.std(new) else None
                        error_pairs.append({"reference": previous["id"], "residual_correlation": correlation})
            verification["error_analysis"]["complementarity"] = error_pairs
        if not verification["passed"]:
            verification.setdefault(
                "failure_type", "validation" if verification["checks"].get("execution_success") else "execution"
            )
            self.repo.event(
                "failure",
                experiment=identity,
                attempt=self.attempt,
                failure_type=verification["failure_type"],
                evidence=f"{prefix}.validation.json",
            )
        self.repo.publish(f"{prefix}.validation.json", verification)
        self.current_evidence.add(f"{prefix}.validation.json")
        self.last_validation = verification
        self.audit_reads = set()
        self.current["attempts"].append(
            {"attempt": self.attempt, "code": f"{prefix}.code.py", "validation": f"{prefix}.validation.json"}
        )
        self.repo.event("experiment_executed", experiment=identity, attempt=self.attempt, passed=verification["passed"])
        return verification

    def audit_context(self):
        if self.last_validation is None:
            raise ValueError("execution has not produced verification evidence")
        code_id = self.current["attempts"][-1]["code"]
        prefix = code_id.removesuffix(".code.py")
        return {
            "task": self.task.public(),
            "card": self.current["card"],
            "code": self.repo.resolve(code_id).read_text(encoding="utf-8"),
            "validation": self.last_validation,
            "current_artifact_ids": {
                "code": code_id,
                "validation": f"{prefix}.validation.json",
            },
            "required_pass_citations": [
                f"{prefix}.{suffix}" for suffix in ("code.py", "validation.json", "execution.json", "runner.json")
            ],
            "current_metadata_reads": [
                identity
                for identity in (f"{prefix}.execution.json", f"{prefix}.runner.json")
                if identity in self.current_evidence
            ],
            "reference_experiments": [
                {
                    "id": row["id"],
                    "card": row["card"],
                    "status": row["status"],
                    "value": row.get("value"),
                    "card_evidence": f"{row['id']}.card.json",
                }
                for row in self.history
                if row["id"] in self.current["parents"]
            ],
            "history": [
                {"id": row["id"], "status": row["status"], "value": row.get("value"), "model": row["card"]["model"]}
                for row in self.history[-10:]
            ],
            "evidence_ids": sorted(self.current_evidence),
            "evidence_feedback": self.current.get("evidence_feedback"),
            "note": (
                "No Executor narrative or conversation is supplied. "
                "Read logs/metadata through the evidence tool. Never infer PASS from exit status alone."
            ),
        }

    def read_evidence(self, artifact_id):
        historical = artifact_id in self.repo.registry and any(
            artifact_id.startswith(row["id"] + ".") for row in self.history
        )
        public_task = artifact_id in {"task.json", "data-profile.json"}
        outside_scope = not public_task and artifact_id not in self.current_evidence and not historical
        if outside_scope or artifact_id.endswith((".joblib", ".csv")):
            raise ValueError("artifact is outside the auditor's text evidence scope")
        path = self.repo.resolve(artifact_id)
        if path.stat().st_size > 32000:
            raise ValueError("artifact exceeds text evidence limit")
        content = path.read_text(encoding="utf-8")
        self.audit_reads.add(artifact_id)
        return content

    def continuation_directive(self):
        """Reassert live controller state after native context shaping; no new role."""
        if self.current is None:
            terminal = (
                len(self.history) >= self.task.limits.max_experiments or self.failures >= self.task.limits.max_failures
            )
            action = (
                "finish_run" if terminal
                else "submit_plan for the next distinct hypothesis, or finish_run with a justified stopping reason"
            )
        elif not self.last_validation or not self.last_validation["passed"]:
            action = f"run_candidate for {self.current['id']} attempt {self.attempt}"
        else:
            action = "read the current required execution/Runner evidence and submit_audit"
        return (
            f"Live Controller state: {len(self.history)} of {self.task.limits.max_experiments} experiments closed. "
            f"Next action: {action}. Continue through the supplied tools now. "
            "A progress summary does not advance or finish the experiment program. "
            "Preserve the fixed task constraints and never invent results."
        )

    def record_missing_candidate(self, reason):
        prefix = f"{self.current['id']}.a{self.attempt}"
        self.last_validation = {
            "passed": False,
            "checks": {"candidate_submitted": False},
            "value": None,
            "metric": self.task.metric,
            "error_analysis": {},
            "warnings": [reason],
        }
        identity = f"{prefix}.validation.json"
        self.repo.publish(identity, self.last_validation)
        self.current_evidence.add(identity)
        self.current["attempts"].append({"code": None, "validation": identity, "candidate_submitted": False})
        self.repo.event("candidate_not_submitted", experiment=self.current["id"], attempt=self.attempt, reason=reason)

    def reject_failed_execution(self):
        if self.last_validation is None or self.last_validation["passed"]:
            raise ValueError("deterministic rejection requires failed verification")
        reference = self.current["attempts"][-1]["validation"]
        self.repo.event(
            "llm_audit_skipped",
            experiment=self.current["id"],
            attempt=self.attempt,
            reason="deterministic_verification_failed",
        )
        return self.audit(
            {
                "verdict": "REJECT",
                "findings": [{"claim": "Deterministic verification failed", "evidence": [reference]}],
                "next_action": "Correct failed checks and the exact diagnostic warnings; retain the approved card",
            },
            origin="controller_deterministic",
        )

    def audit_without_reviewer(self):
        if self.task.audit_policy != "deterministic_ablation" or not self.last_validation["passed"]:
            raise ValueError("deterministic ablation requires explicit task policy and passed validation")
        refs = self.audit_context()["required_pass_citations"]
        for ref in refs:
            self.read_evidence(ref)
        return self.audit(
            {
                "verdict": "PASS",
                "issue": "none",
                "findings": [
                    {
                        "claim": "Explicit deterministic-only ablation; no scientific reviewer participated",
                        "evidence": refs,
                    }
                ],
                "next_action": "retain deterministic evidence",
            },
            origin="controller_ablation",
        )

    def audit(self, payload, *, origin="llm"):
        if self.last_validation is None:
            raise ValueError("cannot audit before execution")
        authorized_ablation = origin == "controller_ablation" and self.task.audit_policy == "deterministic_ablation"
        if (
            not authorized_ablation
            and origin != "llm"
            and (origin != "controller_deterministic" or payload.get("verdict") != "REJECT")
        ):
            raise ValueError("Controller-origin decisions may only reject; PASS requires model audit")
        for artifact_id in self.current_evidence:
            self.repo.resolve(artifact_id)
        audited = verify_audit(payload, self.current_evidence, self.last_validation["passed"])
        prefix = f"{self.current['id']}.a{self.attempt}"
        if audited["verdict"] == "PASS":
            required_reads = {f"{prefix}.execution.json", f"{prefix}.runner.json"}
            required_citations = required_reads | {f"{prefix}.code.py", f"{prefix}.validation.json"}
            citations = {reference for finding in audited["findings"] for reference in finding["evidence"]}
            reviewed = payload.get("reviewed_artifacts")
            expected = {
                name: f"{prefix}.{suffix}"
                for name, suffix in {
                    "code": "code.py",
                    "validation": "validation.json",
                    "execution": "execution.json",
                    "runner": "runner.json",
                }.items()
            }
            if reviewed == expected:
                citations.update(reviewed.values())
            if not required_reads.issubset(self.audit_reads) or not required_citations.issubset(citations):
                audited = {
                    "verdict": "INSUFFICIENT_EVIDENCE",
                    "findings": audited["findings"],
                    "next_action": (
                        "Read current execution/runner records and cite current code, validation and execution evidence"
                    ),
                }
        # A mechanical evidence omission gets one new assessment on the same immutable attempt.
        issue = payload.get("issue", "none") if isinstance(payload, dict) else "evidence"
        if issue in {"scientific", "disagreement"}:
            audited = {**audited, "verdict": "REJECT" if issue == "scientific" else "INSUFFICIENT_EVIDENCE"}
        if (
            issue not in {"scientific", "disagreement"}
            and self.last_validation["passed"]
            and isinstance(payload, dict)
            and payload.get("verdict") in {"PASS", "INSUFFICIENT_EVIDENCE"}
            and audited["verdict"] == "INSUFFICIENT_EVIDENCE"
            and not self.current.get("evidence_feedback")
            and self.task.limits.evidence_repairs
            and self.recoveries < self.task.limits.global_recoveries
        ):
            self.recoveries += 1
            self.current["evidence_feedback"] = audited["next_action"]
            self.repo.publish(f"{prefix}.evidence-repair.json", {"submission": payload, "assessment": audited})
            self.repo.event(
                "recovery",
                experiment=self.current["id"],
                attempt=self.attempt,
                failure_type="evidence",
                action="evidence_repair",
            )
            return "evidence_repair"
        audited["origin"] = origin
        self.repo.publish(f"{prefix}.audit.json", audited)
        self.current["attempts"][-1]["audit"] = f"{prefix}.audit.json"
        accepted = audited["verdict"] == "PASS" and self.last_validation["passed"]
        self.repo.event(
            "audit_completed",
            experiment=self.current["id"],
            attempt=self.attempt,
            verdict=audited["verdict"],
            origin=origin,
        )
        if not accepted:
            failure_type = (
                issue
                if issue in {"scientific", "disagreement", "evidence"}
                else self.last_validation.get(
                    "failure_type", "evidence" if audited["verdict"] == "INSUFFICIENT_EVIDENCE" else "implementation"
                )
            )
            self.repo.event(
                "audit_disposition",
                experiment=self.current["id"],
                failure_type=failure_type,
                evidence=f"{prefix}.audit.json",
                verdict=audited["verdict"],
            )
        if (
            not accepted
            and issue not in {"scientific", "disagreement"}
            and not self.current.get("evidence_feedback")
            and self.recoveries < self.task.limits.global_recoveries
            and self.attempt < self.task.limits.repair_attempts
        ):
            self.recoveries += 1
            self.repo.event("recovery", experiment=self.current["id"], action="code_repair", attempt=self.attempt)
            self.attempt += 1
            self.current["repair_feedback"] = {"audit": audited, "validation": self.last_validation}
            self.last_validation = None
            return "repair"
        self.current.update(
            status="accepted" if accepted else "failed",
            value=self.last_validation.get("value") if accepted else None,
            failure=None if accepted else audited["verdict"],
            error_analysis=self.last_validation.get("error_analysis", {}),
            failed_checks=[name for name, passed in self.last_validation["checks"].items() if not passed],
            failure_details=[] if accepted else self.last_validation.get("warnings", []) + [audited["next_action"]],
            observed_validation_value=self.last_validation.get("value"),
        )
        if not accepted:
            self.failures += 1
        self.repo.event(
            "reservation_released",
            experiment=self.current["id"],
            actual_tokens=self.budget.tokens - self.opening_tokens,
        )
        self.cost_samples.append(max(1024, self.budget.tokens - self.opening_tokens))
        self.history.append(self.current)
        self.repo.publish(f"{self.current['id']}.analysis.json", analyze(self.history, self.task.metric))
        self.repo.publish(f"{self.current['id']}.memory.json", self.memory_snapshot())
        self.repo.event(
            "experiment_completed",
            experiment=self.current["id"],
            status=self.current["status"],
            value=self.current["value"],
        )
        self.current, self.last_validation = None, None
        return "next"

    def interrupted(self, reason):
        if self.current:
            self.current.update(status="interrupted", value=None, failure=reason)
            self.history.append(self.current)
            self.repo.publish(f"{self.current['id']}.analysis.json", analyze(self.history, self.task.metric))
            self.current = None

    async def final_evaluation(self):
        analysis = analyze(self.history, self.task.metric)
        if not analysis["best"]:
            return None
        self.budget.check_time()
        selected = next(row for row in self.history if row["id"] == analysis["best"])
        self.current = selected
        source_path = self.repo.resolve(selected["attempts"][-1]["code"])
        self.repo.event("selection_frozen", experiment=selected["id"], code_sha256=file_hash(source_path))
        self.repo.publish(
            "selection.json",
            {
                "experiment": selected["id"],
                "code": selected["attempts"][-1]["code"],
                "validation": selected["attempts"][-1]["validation"],
                "policy": "best accepted validation result; ties retain earlier experiment",
            },
        )
        result = {}
        self.final = result
        try:
            for partition in ["holdout", "external"] if self.task.test_csv else ["holdout"]:
                if partition == "external" and self.task.final_refit and not result["holdout"]["passed"]:
                    break
                self.budget.check_time()
                execution = await self._execute(
                    source_path.read_text(encoding="utf-8"),
                    partition,
                    self.repo.root / "executions" / f"final-{partition}",
                )
                result[partition] = validate(
                    execution=execution,
                    card=selected["card"],
                    card_id=selected["id"],
                    source_path=source_path,
                    prepared=self.prepared,
                    task=self.task,
                    partition=partition,
                )
                self.budget.execution_seconds += execution.seconds
                for name in ("predictions.csv", "execution.json", "model.joblib"):
                    output = execution.directory / "output" / name
                    if output.is_file():
                        self.repo.publish(f"final-{partition}.{name}", source=output)
                self.repo.publish(f"final-{partition}.validation.json", result[partition])
                if partition == "external" and result[partition]["passed"]:
                    import pandas as pd

                    predictions = pd.read_csv(execution.directory / "output" / "predictions.csv")
                    from .submission import build_submission

                    destination = execution.directory / "submission.csv"
                    try:
                        result["submission"] = build_submission(self.task, self.prepared, predictions, destination)
                        self.repo.publish("final-external.submission.csv", source=destination)
                    except (ValueError, KeyError, OSError, TypeError) as exc:
                        result["submission"] = {"passed": False, "error_type": type(exc).__name__}
                    self.repo.publish("final-external.submission-validation.json", result["submission"])
        finally:
            self.current = None
        self.final = result
        return result

    def finish(self, reason):
        self.interrupted(reason)
        self.repo.verify_all()
        return write_report(
            self.repo,
            self.task,
            self.history,
            analyze(self.history, self.task.metric),
            self.budget.snapshot(),
            reason,
            self.final,
        )
