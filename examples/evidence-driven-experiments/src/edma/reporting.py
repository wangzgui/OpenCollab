import importlib.metadata
import json
import platform

from . import OPEN_COLLAB_COMMIT


def write_report(repository, task, history, analysis, budget, stop_reason, final=None):
    report = {
        "task": task.public(),
        "experiments": history,
        "analysis": analysis,
        "budget": budget,
        "stop_reason": stop_reason,
        "final": final,
        "framework_commit": OPEN_COLLAB_COMMIT,
        "platform": platform.platform(),
        "limitations": [
            "No claim of causal benefit from agent roles before controlled experiments",
            "Static leakage checks are incomplete",
            "Adaptive validation comparisons are exploratory",
            "Provider resource-package consumption and cash charges require billing reconciliation",
        ],
    }
    final = final or {}
    report["internal_experiment_success"] = bool(analysis["best"] and final.get("holdout", {}).get("passed"))
    report["external_prediction_required"] = bool(task.test_csv)
    report["external_prediction_success"] = bool(final.get("external", {}).get("passed")) if task.test_csv else None
    report["submission_success"] = bool(final.get("submission", {}).get("passed")) if task.test_csv else None
    report["application_success"] = report["internal_experiment_success"] and (
        not task.test_csv or bool(report["external_prediction_success"] and report["submission_success"])
    )
    report["completion_status"] = (
        "complete"
        if report["application_success"] and not any(row["status"] == "interrupted" for row in history)
        else "partial"
        if analysis["best"]
        else "unaccepted"
        if history
        else "failed"
    )
    report["organization"] = (
        "single-compressed"
        if task.mode == "single" and task.limits.history_trigger_tokens
        else "single-persistent"
        if task.mode == "single"
        else "multi"
    )
    if task.audit_policy == "deterministic_ablation":
        report["organization"] += "-without-auditor"
    report["audit_policy"] = task.audit_policy
    report["versions"] = {}
    for package in ("opencollab", "evidence-driven-experiments", "numpy", "pandas", "scikit-learn"):
        try:
            report["versions"][package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            report["versions"][package] = None
    path = repository.root / "summary.json"
    repository._atomic(path, report)
    lines = [
        "# Experiment report",
        "",
        f"Stop reason: `{stop_reason}`",
        f"Mode: `{task.mode}`; metric: `{task.metric}`",
        f"Complete task success: `{report['application_success']}`; "
        f"internal: `{report['internal_experiment_success']}`; "
        f"external: `{report['external_prediction_success']}`; submission: `{report['submission_success']}`",
        "",
        "| Experiment | Status | Validation metric | Seconds |",
        "|---|---|---:|---:|",
    ]
    for row in history:
        lines.append(f"| {row['id']} | {row['status']} | {row.get('value')} | {row.get('seconds', 0):.3f} |")
    lines += [
        "",
        f"Selected experiment: `{analysis['best']}`",
        "",
        "## Resources",
        "",
        "```json",
        json.dumps(budget, indent=2),
        "```",
        "",
        "## Final evaluation",
        "",
        "```json",
        json.dumps(final, indent=2),
        "```",
        "",
        "## Evidence",
        "",
        "See registry.json, events.jsonl, artifacts/ and opencollab/.",
        "",
        "## Limitations",
        "",
    ]
    lines.extend("- " + item for item in report["limitations"])
    (repository.root / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report
