"""Run identical offline C1 probes against explicit Before/After source trees."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='append', required=True, help='label=/absolute/source/tree')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    original = here.parent / 'c1-review-20261203'
    args.output.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for name in ('OPENCOLLAB_API_KEY', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY'):
        env.pop(name, None)
    rows = []
    for specification in args.source:
        label, source = specification.split('=', 1)
        env['PYTHONPATH'] = str(Path(source).resolve())
        for repeat in range(1, 4):
            cases = [
                ('session-cleanup', 'reproduce_close.py', ['--entry', 'session', '--trigger', 'cleanup']),
                ('session-caller', 'reproduce_close.py', ['--entry', 'session', '--trigger', 'caller']),
                ('client-caller', 'reproduce_close.py', ['--entry', 'client', '--trigger', 'caller']),
                ('session-normal', 'reproduce_close.py', ['--entry', 'session', '--trigger', 'normal']),
                ('client-normal', 'reproduce_close.py', ['--entry', 'client', '--trigger', 'normal']),
                ('socket-gated', 'loopback_close.py', []),
                ('socket-normal', 'loopback_close.py', ['--normal']),
            ]
            for case, script, options in cases:
                name = f'{label}-r{repeat}-{case}'
                result = subprocess.run(
                    [sys.executable, str(original / script), *options], cwd=source,
                    env=env, capture_output=True, text=True, timeout=30,
                )
                (args.output / (name + '.stdout.json')).write_text(result.stdout)
                (args.output / (name + '.stderr.txt')).write_text(result.stderr)
                row = {'source': label, 'source_path': source, 'repeat': repeat,
                       'case': case, 'exit_code': result.returncode}
                try:
                    row['observation'] = json.loads(result.stdout)
                except ValueError:
                    row['observation'] = None
                rows.append(row)
                print(name, result.returncode, flush=True)
    (args.output / 'comparison.json').write_text(json.dumps(rows, indent=2) + '\n')


if __name__ == '__main__':
    main()
