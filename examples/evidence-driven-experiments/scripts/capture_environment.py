"""Record reproducibility metadata without copying credentials or daemon identity."""

import argparse
import importlib.metadata
import json
import platform
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    args = parser.parse_args()
    record = {
        "python": sys.version,
        "platform": platform.platform(),
        "model_api": "not configured or called",
        "transport_in_acceptance": "scripted TEST ONLY; real framework and sandbox",
        "versions": {},
    }
    for package in ("opencollab", "numpy", "pandas", "scikit-learn", "pytest", "openai", "anthropic"):
        record["versions"][package] = importlib.metadata.version(package)
    result = subprocess.run(
        ["docker", "info", "--format", "{{json .}}"], capture_output=True, text=True, check=True, timeout=15
    )
    info = json.loads(result.stdout)
    record["docker"] = {
        name: info.get(name)
        for name in (
            "ServerVersion",
            "KernelVersion",
            "OSType",
            "Driver",
            "CgroupVersion",
            "SecurityOptions",
            "MemoryLimit",
            "SwapLimit",
            "PidsLimit",
            "CpuCfsQuota",
        )
    }
    image = subprocess.run(
        ["docker", "image", "inspect", "edma-worker:0.1"], capture_output=True, text=True, check=True, timeout=15
    )
    record["current_worker_image"] = json.loads(image.stdout)[0]["Id"]
    with open(args.output, "w", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)


if __name__ == "__main__":
    main()
