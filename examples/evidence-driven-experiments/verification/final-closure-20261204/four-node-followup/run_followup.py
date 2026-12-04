"""Bounded, sequential Before/After verification of four specified pytest nodes."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

NODES = {
    'False-source': 'tests/agents/test_session_snapshot_runtime.py::'
                    'test_snapshot_authored_workflow_processes_belong_to_each_session[False-source]',
    'True-branch': 'tests/agents/test_session_snapshot_runtime.py::'
                   'test_snapshot_authored_workflow_processes_belong_to_each_session[True-branch]',
    'True-source': 'tests/agents/test_session_snapshot_runtime.py::'
                   'test_snapshot_authored_workflow_processes_belong_to_each_session[True-source]',
    'rebase-local': 'tests/runtime/test_worktree_history_integration.py::'
                    'test_a_repair_survives_history_integration[rebase-local]',
}
COMMITS = {'before': '0d041faca476124d27f9e1d8ce9090decbfc166b',
           'after': 'c2be613124529c093b9693e1b63e53c387c8a3a9'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--per-test-seconds', type=int, default=60)
    parser.add_argument('--total-seconds', type=int, default=600)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {'before': args.before.resolve(), 'after': args.after.resolve()}
    env = os.environ.copy()
    for key in ('OPENCOLLAB_API_KEY', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY'):
        env.pop(key, None)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    versions = {}
    for label, source in sources.items():
        head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], env=env, text=True).strip()
        assert head == COMMITS[label], (label, head)
        dirty = subprocess.check_output(
            ['git', '-C', str(source), 'diff', 'HEAD', '--', 'opencollab', 'tests'], env=env)
        assert not dirty, f'{label}: tracked source/test changes'
        files = {node.split('::')[0] for node in NODES.values()}
        versions[label] = {'commit': head, 'source': str(source), 'test_hashes': {
            name: hashlib.sha256((source / name).read_bytes()).hexdigest() for name in sorted(files)}}
    assert versions['before']['test_hashes'] == versions['after']['test_hashes']
    manifest = {'sources': versions, 'python': sys.version, 'executable': sys.executable,
                'platform': platform.platform(), 'cwd': 'isolated source for each invocation',
                'dependencies': {name: importlib.metadata.version(name) for name in ('pytest', 'openai', 'httpx')},
                'path': env['PATH'], 'virtual_env': env.get('VIRTUAL_ENV'), 'nodes': NODES,
                'per_test_seconds': args.per_test_seconds, 'total_seconds': args.total_seconds,
                'policy': ('One fresh process per node/version; only differing outcomes '
                           'trigger two further paired repetitions.'),
                'max_repetitions_per_node_version': 3, 'live_model_calls': 0}
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    start = time.monotonic()
    results = []

    def run(label, name, repeat):
        remaining = args.total_seconds - (time.monotonic() - start)
        if remaining < args.per_test_seconds + 15:
            return None
        directory = args.output / f'{name}-{label}-r{repeat}'
        directory.mkdir()
        command = [sys.executable, str(Path(__file__).with_name('run_one.py')), '--source', str(sources[label]),
                   '--result', str(directory / 'results.xml'), NODES[name]]
        before = time.monotonic()
        with (directory / 'stdout.log').open('w') as stdout, (directory / 'stderr.log').open('w') as stderr:
            process = subprocess.Popen(command, cwd=sources[label], env=env, stdout=stdout,
                                       stderr=stderr, start_new_session=True)
            timed_out = False
            try:
                code = process.wait(timeout=args.per_test_seconds)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(process.pid, signal.SIGINT)
                try:
                    code = process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    code = process.wait(timeout=5)
        junit = directory / 'results.xml'
        cases = ET.parse(junit).findall('.//testcase') if junit.exists() else []
        outcome = 'not_completed'
        if cases:
            case = cases[0]
            outcome = 'failed' if case.find('failure') is not None or case.find('error') is not None else (
                'skipped' if case.find('skipped') is not None else 'passed')
        if timed_out:
            outcome = 'timeout'
        if code != 0 and outcome == 'passed':
            outcome = 'process_error'
        row = {'version': label, 'node': name, 'repeat': repeat, 'nodeid': NODES[name], 'command': command,
               'exit_code': code, 'outcome': outcome, 'timed_out': timed_out, 'junit_exists': junit.exists(),
               'seconds': time.monotonic() - before, 'directory': directory.name}
        (directory / 'result.json').write_text(json.dumps(row, indent=2) + '\n')
        results.append(row)
        (args.output / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
        print(json.dumps(row), flush=True)
        return row

    for index, name in enumerate(NODES):
        order = ('before', 'after') if index % 2 == 0 else ('after', 'before')
        pair = [run(label, name, 1) for label in order]
        if any(row is None for row in pair):
            break
        if pair[0]['outcome'] != pair[1]['outcome']:
            for repeat in (2, 3):
                for label in reversed(order):
                    run(label, name, repeat)
    (args.output / 'finished.json').write_text(json.dumps({
        'seconds': time.monotonic() - start, 'invocations': len(results),
        'coverage': {name: {v: sum(r['node'] == name and r['version'] == v for r in results)
                            for v in sources} for name in NODES}}, indent=2) + '\n')


if __name__ == '__main__':
    main()
