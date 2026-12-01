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
            "No provider API is configured by this package",
        ],
    }
    report["application_success"] = bool(analysis["best"] and final and final.get("holdout", {}).get("passed"))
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
