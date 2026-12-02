"""Publish real-run evidence extracts; retain full private repositories separately."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--destination", required=True, type=Path)
    parser.add_argument("--archives", required=True, type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    args.archives.mkdir(parents=True, exist_ok=True)
    index = args.destination / "index.json"
    records = json.loads(index.read_text()) if index.exists() else []
    for source in args.runs:
        source = source.resolve()
        target = args.destination / source.name
        if target.exists() or (args.archives / source.name).exists():
            raise ValueError("do not overwrite published evidence or private archives")
        target.mkdir()
        manifest = []
        # No inputs, evaluation labels, serialized models, workspace or sandbox copies.
        candidates = [p for p in source.iterdir() if p.is_file() and p.suffix in {".json", ".md", ".jsonl"}]
        candidates.extend(source.glob("reproduction*/artifacts/reproduction.json"))
        for case in source.glob("s[0-9][0-9]"):
            candidates.extend(path for path in case.rglob("*")
                              if path.is_file() and path.suffix in {".json", ".jsonl", ".journal"})
        for directory in ("artifacts", "opencollab"):
            candidates.extend(
                p for p in (source / directory).rglob("*")
                if p.is_file() and p.suffix in {".json", ".jsonl", ".journal", ".py", ".log", ".csv"}
            )
        for path in sorted(candidates):
            relative = path.relative_to(source)
            content = path.read_bytes()
            output = target / relative
            if output.suffix == ".py":
                # Recorded candidate failures are evidence, not importable project modules.
                output = output.with_name(output.name + ".txt")
            output.parent.mkdir(parents=True, exist_ok=True)
            parts = []
            if len(content) <= 480000:
                output.write_bytes(content)
            else:
                # Byte parts are lossless; concatenate in order to recover the original.
                for n, start in enumerate(range(0, len(content), 400000)):
                    part = output.with_name(output.name + f".part{n:03d}")
                    part.write_bytes(content[start:start + 400000])
                    parts.append(part.relative_to(target).as_posix())
            manifest.append({
                "path": relative.as_posix(), "bytes": len(content),
                "published_path": output.relative_to(target).as_posix(),
                "sha256": hashlib.sha256(content).hexdigest(), "parts": parts,
            })
        summary = json.loads((source / "summary.json").read_text()) if (source / "summary.json").exists() else {}
        record = {
            "run": source.name, "application_success": summary.get("application_success"),
            "stop_reason": summary.get("stop_reason"), "tokens": summary.get("budget", {}).get("tokens"),
            "type": "real_provider_publication_extract", "not_a_complete_run_repository": True,
            "excluded": ["private-data", "serialized models", "raw sandbox input/output", "lock files"],
            "complete_private_archive": source.name, "files": manifest,
        }
        (target / "PUBLICATION.json").write_text(json.dumps(record, indent=2) + "\n")
        shutil.copytree(source, args.archives / source.name, ignore=shutil.ignore_patterns("*.lock"))
        records.append({k: v for k, v in record.items() if k != "files"})
    index.write_text(json.dumps(records, indent=2) + "\n")
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
