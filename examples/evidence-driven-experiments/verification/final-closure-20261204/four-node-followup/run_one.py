"""Run one unchanged test through the existing offline source-checking launcher."""
from __future__ import annotations

import importlib.util
from pathlib import Path


def main():
    launcher = Path(__file__).resolve().parents[2] / 'deep-source-audit/run_offline_tests.py'
    spec = importlib.util.spec_from_file_location('four_node_offline_launcher', launcher)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main()


if __name__ == '__main__':
    raise SystemExit(main())
