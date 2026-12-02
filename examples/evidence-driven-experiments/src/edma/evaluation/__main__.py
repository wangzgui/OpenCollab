"""Study-only command entry point. Formal execution requires a later approval."""

import argparse
import asyncio
import json
from pathlib import Path

from ..live import safe_cli_error
from ..provider import ProviderSettings
from .ledger import EvaluationLedger


def open_ledger(path):
    if not path.exists():
        return EvaluationLedger(path)
    caps = json.loads(path.read_text())["authorization"]
    return EvaluationLedger(path, total=sum(caps.values()), compatibility_cap=caps["smoke"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare")
    prep.add_argument("--archives", type=Path, required=True)
    prep.add_argument("--output", type=Path, required=True)
    prep.add_argument(
        "--definitions", type=Path, default=Path(__file__).resolve().parents[3] / "benchmarks/edma5/tasks.json"
    )
    refs = commands.add_parser("references")
    refs.add_argument("--data", type=Path, required=True)
    refs.add_argument("--output", type=Path, required=True)
    probe = commands.add_parser("probe")
    probe.add_argument("--ledger", type=Path, required=True)
    probe.add_argument("--funding", type=Path, required=True)
    probe.add_argument("--output", type=Path, required=True)
    smoke = commands.add_parser("smoke")
    smoke.add_argument("task", type=Path)
    smoke.add_argument("--mode", choices=["single", "multi"], required=True)
    smoke.add_argument("--ledger", type=Path, required=True)
    smoke.add_argument("--funding", type=Path, required=True)
    smoke.add_argument("--output", type=Path, required=True)
    freeze = commands.add_parser("freeze")
    freeze.add_argument("--data", type=Path, required=True)
    freeze.add_argument("--references", type=Path, required=True)
    freeze.add_argument("--output", type=Path, required=True)
    freeze.add_argument("--revision", required=True)
    freeze.add_argument("--compatibility", nargs="+", type=Path, required=True)
    for name in ("authorize", "run-next-pair"):
        command = commands.add_parser(name)
        command.add_argument("--manifest", type=Path, required=True)
        command.add_argument("--ledger", type=Path, required=True)
        command.add_argument("--funding", type=Path, required=True)
        if name == "run-next-pair":
            command.add_argument("--runs", type=Path, required=True)
    analysis = commands.add_parser("analyze")
    analysis.add_argument("--manifest", type=Path, required=True)
    analysis.add_argument("--runs", type=Path, required=True)
    analysis.add_argument("--references", type=Path, required=True)
    analysis.add_argument("--output", type=Path, required=True)
    replay = commands.add_parser("reproduce")
    replay.add_argument("--manifest", type=Path, required=True)
    replay.add_argument("--runs", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            from .data import prepare_suite

            result = prepare_suite(args.definitions, args.archives, args.output)
            result = {"prepared_tasks": list(result), "output": str(args.output)}
        elif args.command == "references":
            from .preflight import references

            result = references(args.data, args.output)
            result = {k: {m: v["passed"] for m, v in rows.items()} for k, rows in result.items()}
        elif args.command == "smoke":
            from ..contracts import Task
            from .run import execute

            task = Task.load(args.task.resolve())
            if task.limits.total_tokens > 50000 or task.limits.max_experiments != 1:
                raise ValueError("compatibility smoke requires one synthetic experiment and <=50K tokens")
            task.mode = args.mode
            result = asyncio.run(execute(task, args.output, args.funding, open_ledger(args.ledger), phase="smoke"))
        elif args.command == "freeze":
            from .study import freeze

            result = freeze(
                args.data, args.references, args.output, revision=args.revision, compatibility=args.compatibility
            )
        elif args.command == "authorize":
            from .study import authorize

            result = authorize(open_ledger(args.ledger), args.manifest, args.funding)
        elif args.command == "run-next-pair":
            from .study import run_next_pair

            result = asyncio.run(run_next_pair(args.manifest, args.runs, args.funding, open_ledger(args.ledger)))
        elif args.command == "analyze":
            from .metrics import aggregate

            result = aggregate(args.manifest, args.runs, args.output, args.references)
        elif args.command == "reproduce":
            from ..reproduction import reproduce

            result = []
            for cell in json.loads(args.manifest.read_text())["runs"]:
                root = args.runs / cell["run_id"]
                if not (root / "artifacts/selection.json").exists():
                    result.append({"run_id": cell["run_id"], "status": "no_accepted_selection"})
                    continue
                destination = root / "reproduction-selected"
                if destination.exists():
                    result.append({"run_id": cell["run_id"], "status": "already_recorded"})
                    continue
                try:
                    row = reproduce(root, destination)
                    result.append({"run_id": cell["run_id"], "passed": row["metric_matches"]})
                except Exception as exc:
                    failure = {"run_id": cell["run_id"], "passed": False, "error": safe_cli_error(exc)}
                    root.mkdir(parents=True, exist_ok=True)
                    (root / "reproduction-error.json").write_text(json.dumps(failure))
                    result.append(failure)
        else:
            from ..compatibility import probe as run_probe

            result = asyncio.run(
                run_probe(
                    args.output.resolve(),
                    args.funding.resolve(),
                    ledger=open_ledger(args.ledger),
                    settings=ProviderSettings(model="glm-4.6v", max_output_tokens=512),
                )
            )
        print(json.dumps(result, indent=2))
        if args.command == "smoke" and not result["application_success"]:
            raise SystemExit(1)
        if args.command == "probe" and not result["completed"]:
            raise SystemExit(1)
    except Exception as exc:
        print(json.dumps({"success": False, "error": safe_cli_error(exc)}))
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
