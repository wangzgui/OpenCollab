"""Restore one original raw diagnostic to a new destination."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).parent/'raw-results'
    entries = json.loads((root/'index.json').read_text())
    entry = next(row for row in entries if row['name'] == args.name)
    names = entry['parts'] or [entry['name']]
    data = b''.join((root/name).read_bytes() for name in names)
    assert len(data) == entry['bytes']
    assert hashlib.sha256(data).hexdigest() == entry['sha256']
    with args.output.open('xb') as stream:
        stream.write(data)
    print(json.dumps({'restored': args.name, 'bytes': len(data)}))


if __name__ == '__main__':
    main()
