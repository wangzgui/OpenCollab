from __future__ import annotations

import argparse
import asyncio
import json
import platform
from pathlib import Path

from . import OPEN_COLLAB_COMMIT
from .contracts import Task
from .data import prepare
from .execution.runner import DockerRunner
from .memory import Repository


def fixtures(directory: Path):
    import numpy as np
    import pandas as pd
    from sklearn.datasets import load_diabetes, load_iris

    directory.mkdir(parents=True, exist_ok=True)
    cases = [
        ("iris", load_iris(as_frame=True), "classification", "accuracy"),
        ("diabetes", load_diabetes(as_frame=True), "regression", "rmse"),
    ]
    for name, dataset, kind, metric in cases:
        frame = dataset.frame.rename(columns={"target": "label"})
        frame.to_csv(directory / f"{name}.csv", index=False)
        task = {
            "csv": f"{name}.csv",
            "target": "label",
            "description": f"Explore a small {kind} task on sklearn's bundled {name} dataset",
            "kind": kind,
            "metric": metric,
        }
        (directory / f"{name}.json").write_text(json.dumps(task, indent=2))
    rng = np.random.default_rng(42)
    x = rng.normal(size=240)
    pd.DataFrame(
        {
            "signal": x,
            "noise": rng.normal(size=240),
            "group": np.where(x > 0, "a", "b"),
            "missing": np.where(x > 1, np.nan, x),
            "label": (x + rng.normal(scale=0.3, size=240) > 0).astype(int),
        }
    ).to_csv(directory / "synthetic.csv", index=False)
    (directory / "synthetic.json").write_text(
        json.dumps(
            {
                "csv": "synthetic.csv",
                "target": "label",
                "description": "Compare simple pipelines under missing values and categorical features",
                "limits": {"max_experiments": 3},
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(description="Evidence-driven tabular experiments on OpenCollab")
    sub = parser.add_subparsers(dest="command", required=True)
    doctor = sub.add_parser("doctor")
    doctor.add_argument("--image", default="edma-worker:0.2")
    generate = sub.add_parser("make-fixtures")
    generate.add_argument("directory", type=Path)
    profile = sub.add_parser("profile")
    profile.add_argument("task", type=Path)
    profile.add_argument("--output", type=Path, required=True)
    inspect = sub.add_parser("inspect")
    inspect.add_argument("run", type=Path)
    replay = sub.add_parser("reproduce")
    replay.add_argument("run", type=Path)
    replay.add_argument("--output", type=Path, required=True)
    replay.add_argument("--experiment")
    live = sub.add_parser("run", help="Authorized BigModel run; requires local funding confirmation")
    live.add_argument("task", type=Path)
    live.add_argument("--output", type=Path, required=True)
    live.add_argument("--funding", type=Path, required=True)
    live.add_argument("--phase", choices=["smoke", "pilot"], required=True)
    live.add_argument("--mode", choices=["single", "multi"])
    live.add_argument("--pilot-freeze", type=Path)
    live.add_argument("--max-output-tokens", type=int, choices=[1024, 2048, 4096], default=4096)
    compatibility = sub.add_parser("api-probe", help="Real low-cost protocol probes; consumes smoke budget")
    compatibility.add_argument("--output", type=Path, required=True)
    compatibility.add_argument("--funding", type=Path, required=True)
    compatibility.add_argument("--text-only", action="store_true")
    freeze = sub.add_parser("freeze-pilot", help="Validate inputs and freeze code, split, image and settings; no API")
    freeze.add_argument("task", type=Path)
    freeze.add_argument("--output", type=Path, required=True)
    comparison = sub.add_parser("compare-pilot")
    comparison.add_argument("single", type=Path)
    comparison.add_argument("multi", type=Path)
    comparison.add_argument("--output", type=Path, required=True)
    benchmark = sub.add_parser("audit-benchmark")
    benchmark.add_argument("cases", type=Path)
    benchmark.add_argument("--output", required=True, type=Path)
    benchmark.add_argument("--funding", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "audit-benchmark":
        from .benchmark import run
        from .live import safe_cli_error

        try:
            print(json.dumps(asyncio.run(run(args.cases, args.output, args.funding))))
        except Exception as exc:
            print(json.dumps({"success": False, "error": safe_cli_error(exc)}))
            raise SystemExit(2) from None
        return
    if args.command in {"run", "api-probe", "freeze-pilot"}:
        from .live import freeze_pilot, run_live, safe_cli_error

        try:
            if args.command == "api-probe":
                from .compatibility import probe

                result = asyncio.run(probe(args.output.resolve(), args.funding.resolve(), text_only=args.text_only))
                success = result["completed"]
            else:
                task = Task.load(args.task.resolve())
                if args.command == "freeze-pilot":
                    result = freeze_pilot(task, args.output.resolve())
                    success = True
                else:
                    if args.mode:
                        task.mode = args.mode
                    from .provider import ProviderSettings

                    result = asyncio.run(
                        run_live(
                            task,
                            args.output.resolve(),
                            args.funding.resolve(),
                            args.phase,
                            freeze=args.pilot_freeze,
                            settings=ProviderSettings(max_output_tokens=args.max_output_tokens),
                        )
                    )
                    success = result["application_success"]
            print(json.dumps(result, indent=2))
        except Exception as exc:
            print(json.dumps({"success": False, "error": safe_cli_error(exc)}))
            raise SystemExit(2) from None
        if not success:
            raise SystemExit(1)
    elif args.command == "compare-pilot":
        from .study_report import compare

        print(json.dumps(compare(args.single, args.multi, args.output), indent=2))
    elif args.command == "make-fixtures":
        fixtures(args.directory)
        print(args.directory.resolve())
    elif args.command == "profile":
        task = Task.load(args.task.resolve())
        repo = Repository(args.output)
        prepared = prepare(task, repo.root / "private-data")
        repo.publish("data-profile.json", prepared["profile"])
        repo._atomic(repo.root / "private-data" / "protocol.json", prepared["protocol"])
        print(repo.resolve("data-profile.json"))
    elif args.command == "inspect":
        repo = Repository(args.run, create=False)
        print(
            json.dumps(
                {
                    "verified_artifacts": repo.verify_all(),
                    "events": len(repo.history()),
                    "summary": json.loads((repo.root / "summary.json").read_text())
                    if (repo.root / "summary.json").exists()
                    else None,
                },
                indent=2,
            )
        )
    elif args.command == "reproduce":
        from .reproduction import reproduce

        print(json.dumps(reproduce(args.run.resolve(), args.output.resolve(), args.experiment), indent=2))
    else:
        import importlib.metadata

        from .contracts import Limits

        report = {
            "platform": platform.platform(),
            "framework_pin": OPEN_COLLAB_COMMIT,
            "remote_api": "BigModel integration available; doctor never makes API requests",
        }
        try:
            report["opencollab_version"] = importlib.metadata.version("opencollab")
            report["opencollab_import"] = "ok"
        except Exception as exc:
            report["opencollab_import"] = f"{type(exc).__name__}: {exc}"
        try:
            report["sandbox_image"] = DockerRunner(args.image, Limits()).preflight()
        except Exception as exc:
            report["sandbox"] = f"unavailable: {exc}"
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
