"""Acceptance harness: real OpenCollab + real Docker, scripted TEST transport, no API."""

import argparse
import asyncio
from pathlib import Path

from edma.budget import Pricing
from edma.contracts import Task
from edma.workflow import run_with_opencollab
from support import ScriptedModel


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=["single", "multi"], default="multi")
    parser.add_argument(
        "--inject-first-error",
        action="store_true",
        help="TEST ONLY: submit a wrong estimator once to exercise real recovery",
    )
    args = parser.parse_args()
    task = Task.load(args.task.resolve())
    task.mode = args.mode
    if args.inject_first_error and args.mode != "multi":
        parser.error("the injected failure fixture currently supports multi mode only")
    model = ScriptedModel(args.mode, bad_first_candidate=args.inject_first_error)
    result, report = await run_with_opencollab(
        task, args.output, llm=model, pricing=Pricing(0, 0, "TEST ONLY; scripted transport, no paid calls")
    )
    print(
        f"framework={result.status}; application_success={report['application_success']}; "
        f"experiments={len(report['experiments'])}"
    )
    print(args.output.resolve() / "report.md")
    if not result.ok or not report["application_success"]:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
