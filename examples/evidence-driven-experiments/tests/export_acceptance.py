"""Export selected TEST-ONLY evidence, keeping private data/models in local archives."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, nargs="+")
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--archives", type=Path, required=True)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    args.archives.mkdir(parents=True, exist_ok=True)
    records = []
    for source in args.runs:
        summary = json.loads((source / "summary.json").read_text(encoding="utf-8"))
        record = {
            "run": source.name,
            "mode": summary["task"]["mode"],
            "kind": summary["task"]["kind"],
            "application_success": summary["application_success"],
            "experiments": len(summary["experiments"]),
            "attempts": sum(len(row["attempts"]) for row in summary["experiments"]),
            "tokens": summary["budget"]["tokens"],
            "validation": [row["value"] for row in summary["experiments"]],
            "final": summary["final"],
            "versions": summary["versions"],
        }
        destination = args.destination / source.name
        destination.mkdir()
        for name in ("summary.json", "report.md", "events.jsonl"):
            shutil.copyfile(source / name, destination / name)
        (destination / "artifacts").mkdir()
        for path in (source / "artifacts").iterdir():
            if path.suffix in {".json", ".csv", ".py", ".log"} and path.stat().st_size <= 500000:
                shutil.copyfile(path, destination / "artifacts" / path.name)
        # Native trajectories are copied as evidence, without claiming this
        # publication extract is a complete, executable run repository.
        omissions = []
        for path in (source / "opencollab").rglob("*"):
            if not path.is_file():
                continue
            target = destination / "opencollab" / path.relative_to(source / "opencollab")
            target.parent.mkdir(parents=True, exist_ok=True)
            if path.stat().st_size <= 500000:
                shutil.copyfile(path, target)
            elif path.suffix == ".jsonl":
                chunks, size, part = [], 0, 0
                for line in path.read_bytes().splitlines(keepends=True):
                    if len(line) > 400000:
                        omissions.append(
                            {
                                "file": str(path.relative_to(source)),
                                "reason": "one native trace record exceeds publication size",
                                "sha256": hashlib.sha256(line).hexdigest(),
                            }
                        )
                        continue
                    if size + len(line) > 400000 and chunks:
                        target.with_name(target.name + f".part{part:03d}").write_bytes(b"".join(chunks))
                        part, chunks, size = part + 1, [], 0
                    chunks.append(line)
                    size += len(line)
                if chunks:
                    target.with_name(target.name + f".part{part:03d}").write_bytes(b"".join(chunks))
            else:
                omissions.append(
                    {
                        "file": str(path.relative_to(source)),
                        "bytes": path.stat().st_size,
                        "reason": "available in complete local archive",
                    }
                )
        (destination / "PUBLICATION.json").write_text(
            json.dumps(
                {
                    "type": "test_only_publication_extract",
                    "not_a_run_repository": True,
                    "excluded": ["private-data", "serialized models", "raw input directories"],
                    "complete_local_archive": source.name,
                    "omissions": omissions,
                },
                indent=2,
            )
        )
        shutil.copytree(source, args.archives / source.name)
        records.append(record)
    (args.destination / "index.json").write_text(json.dumps(records, indent=2))
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
