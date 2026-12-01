from __future__ import annotations

import json
import os
import time
from pathlib import Path

from .contracts import canonical, file_hash


class Repository:
    """Controller-owned append-only events and immutable published artifacts."""

    def __init__(self, root: Path, *, create=True):
        self.root = root.resolve()
        if create:
            self.root.mkdir(parents=True, exist_ok=False)
            self.root.chmod(0o700)
            (self.root / "artifacts").mkdir()
        self.registry_path = self.root / "registry.json"
        self.registry = json.loads(self.registry_path.read_text()) if self.registry_path.exists() else {}

    def event(self, kind: str, **payload):
        with (self.root / "events.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(canonical({"time": time.time(), "type": kind, **payload}) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def _atomic(self, path: Path, value):
        temporary = path.with_suffix(".pending")
        temporary.write_text(canonical(value), encoding="utf-8")
        temporary.replace(path)

    def publish(self, artifact_id: str, value=None, *, source: Path | None = None):
        if artifact_id in self.registry:
            raise ValueError("artifact already published")
        import re

        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", artifact_id):
            raise ValueError("invalid artifact identity")
        destination = self.root / "artifacts" / artifact_id
        if source is None:
            self._atomic(destination, value)
        else:
            import shutil

            if source.is_symlink() or not source.is_file():
                raise ValueError("artifact must be a regular file")
            shutil.copyfile(source, destination)
        record = {
            "path": str(destination.relative_to(self.root)),
            "sha256": file_hash(destination),
            "bytes": destination.stat().st_size,
        }
        self.registry[artifact_id] = record
        self._atomic(self.registry_path, self.registry)
        return artifact_id

    def resolve(self, artifact_id: str) -> Path:
        record = self.registry[artifact_id]
        path = self.root / record["path"]
        if path.is_symlink() or not path.is_file() or file_hash(path) != record["sha256"]:
            raise ValueError("artifact integrity failure")
        return path

    def read_json(self, artifact_id: str):
        return json.loads(self.resolve(artifact_id).read_text(encoding="utf-8"))

    def history(self):
        return (
            [json.loads(line) for line in (self.root / "events.jsonl").read_text(encoding="utf-8").splitlines()]
            if (self.root / "events.jsonl").exists()
            else []
        )

    def verify_all(self):
        for key in self.registry:
            self.resolve(key)
        return len(self.registry)
