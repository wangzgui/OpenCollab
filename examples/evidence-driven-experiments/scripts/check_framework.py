"""Verify the pinned framework tree while allowing application-only branch commits."""

import subprocess
from pathlib import Path

PIN = "0d041faca476124d27f9e1d8ce9090decbfc166b"
root = Path(__file__).resolve().parents[3]
subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", PIN, "HEAD"], check=True)
subprocess.run(
    ["git", "-C", str(root), "diff", "--exit-code", PIN, "--", "opencollab", "pyproject.toml", "uv.lock"], check=True
)
print("Pinned framework core unchanged:", PIN)
