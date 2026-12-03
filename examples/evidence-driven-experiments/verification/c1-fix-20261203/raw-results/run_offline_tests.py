"""Run audit tests against an exact exported tree with external sockets denied."""
from __future__ import annotations

import argparse
import ipaddress
import os
import socket
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--result', required=True, type=Path)
    args, tests = parser.parse_known_args()
    for name in ('OPENCOLLAB_API_KEY', 'OPENAI_API_KEY', 'ANTHROPIC_API_KEY'):
        os.environ.pop(name, None)
    real_connect = socket.socket.connect

    def connect(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            host = address[0]
            try:
                local = ipaddress.ip_address(host).is_loopback
            except ValueError:
                local = host == 'localhost'
            if not local:
                raise RuntimeError('audit forbids non-loopback socket connections')
        return real_connect(sock, address)

    socket.socket.connect = connect
    os.chdir(args.source)
    sys.path.insert(0, str(args.source.resolve()))
    import pytest

    import opencollab

    assert Path(opencollab.__file__).is_relative_to(args.source.resolve())
    args.result.parent.mkdir(parents=True, exist_ok=True)
    print('AUDITED_SOURCE', opencollab.__file__, flush=True)
    return pytest.main(['-q', '-p', 'no:cacheprovider', '--junitxml=' + str(args.result), *tests])


if __name__ == '__main__':
    raise SystemExit(main())
