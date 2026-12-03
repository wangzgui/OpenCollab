"""Reuse the offline source-checked launcher with optional pytest observation."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest


class Progress:
    """Record diagnostics without changing assertions, selection or timeouts."""

    def __init__(self, directory: Path):
        self.directory = directory
        directory.mkdir(parents=True, exist_ok=True)

    def pytest_runtest_logstart(self, nodeid, location):
        (self.directory / 'current-test.json').write_text(
            json.dumps({'nodeid': nodeid, 'location': location}) + '\n', encoding='utf-8',
        )

    def pytest_runtest_logreport(self, report):
        if report.failed:
            with (self.directory / 'failures.jsonl').open('a', encoding='utf-8') as stream:
                stream.write(json.dumps({
                    'nodeid': report.nodeid, 'phase': report.when, 'longrepr': str(report.longrepr),
                }) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--result', required=True, type=Path)
    parser.add_argument('--progress', type=Path)
    args, targets = parser.parse_known_args()
    launcher = Path(__file__).resolve().parent.parent / 'deep-source-audit' / 'run_offline_tests.py'
    spec = importlib.util.spec_from_file_location('c1_offline_launcher', launcher)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    original = pytest.main

    def observed_main(arguments):
        plugins = [Progress(args.progress)] if args.progress is not None else []
        return original(arguments, plugins=plugins)

    arguments = [str(launcher), '--source', str(args.source), '--result', str(args.result), *targets]
    # Only adapt the test runner's supported plugin argument. Framework Session,
    # LLMClient and cleanup implementations are never replaced by this harness.
    with patch.object(sys, 'argv', arguments), patch.object(pytest, 'main', observed_main):
        return module.main()


if __name__ == '__main__':
    raise SystemExit(main())
