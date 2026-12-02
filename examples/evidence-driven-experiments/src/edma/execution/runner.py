from __future__ import annotations

import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from ..contracts import Limits, canonical, file_hash
from .code_policy import inspect_code


class SandboxUnavailable(RuntimeError):
    pass


@dataclass
class Execution:
    directory: Path
    exit_code: int
    seconds: float
    timed_out: bool
    container_id: str | None
    cleanup_complete: bool
    sandbox_verified: bool
    resources: dict


class DockerRunner:
    """Controller-owned Docker lifecycle. Candidate input never supplies shell commands."""

    def __init__(self, image: str, limits: Limits):
        self.image, self.limits = image, limits

    @staticmethod
    def environment():
        # Docker CLI needs host transport settings; they are not forwarded into containers.
        allowed = {
            "PATH",
            "HOME",
            "USERPROFILE",
            "SYSTEMROOT",
            "DOCKER_HOST",
            "DOCKER_CONTEXT",
            "DOCKER_CONFIG",
            "DOCKER_CERT_PATH",
            "DOCKER_TLS_VERIFY",
            "XDG_RUNTIME_DIR",
        }
        return {key: value for key, value in os.environ.items() if key.upper() in allowed}

    def command(self, *args, timeout=15):
        try:
            return subprocess.run(
                ["docker", *args], env=self.environment(), capture_output=True, text=True, timeout=timeout
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise SandboxUnavailable(f"Docker unavailable: {type(exc).__name__}") from exc

    def preflight(self):
        if os.name == "nt":
            raise SandboxUnavailable("Run the controller in WSL2/Linux, not native Windows")
        probe = self.command("info", "--format", "{{.OSType}}")
        if probe.returncode or probe.stdout.strip() != "linux":
            raise SandboxUnavailable("A running Linux Docker engine is required")
        image = self.command("image", "inspect", self.image)
        if image.returncode:
            raise SandboxUnavailable("Worker image missing; build it explicitly before running")
        return json.loads(image.stdout)[0]["Id"]

    def create_arguments(self, name: str, inputs: Path, image_id=None):
        return [
            "create",
            "--name",
            name,
            "--network=none",
            "--read-only",
            "--user=65534:65534",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--pids-limit",
            str(self.limits.pids),
            "--cpus",
            str(self.limits.cpus),
            "--memory",
            self.limits.memory,
            "--memory-swap",
            self.limits.memory,
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,nodev,size=64m,mode=1777",
            "--tmpfs",
            f"/output:rw,noexec,nosuid,nodev,size={self.limits.max_output_bytes},mode=1777",
            "--mount",
            f"type=bind,source={inputs.resolve()},target=/input,readonly",
            "--env",
            "OMP_NUM_THREADS=1",
            "--env",
            "OPENBLAS_NUM_THREADS=1",
            "--env",
            "MKL_NUM_THREADS=1",
            "--env",
            "PYTHONDONTWRITEBYTECODE=1",
            "--env",
            "PYTHONHASHSEED=0",
            "--workdir=/tmp",
            image_id or self.image,
            "sleep",
            "infinity",
        ]

    def collect_outputs(self, container_id, destination):
        # docker cp does not reliably include tmpfs contents. Stream from the
        # running namespace instead, without extracting untrusted archive paths.
        command = ["docker", "exec", container_id, "tar", "-C", "/output", "-cf", "-", "."]
        with tempfile.TemporaryFile() as stream, tempfile.TemporaryFile() as errors:
            process = subprocess.Popen(command, env=self.environment(), stdout=stream, stderr=errors)
            deadline = time.monotonic() + 15
            while process.poll() is None:
                if (
                    time.monotonic() > deadline
                    or os.fstat(stream.fileno()).st_size > self.limits.max_output_bytes * 2 + 65536
                ):
                    process.kill()
                    process.wait(timeout=5)
                    raise ValueError("output collection exceeded time/size limit")
                time.sleep(0.02)
            if process.returncode:
                raise ValueError("output collection failed")
            if os.fstat(stream.fileno()).st_size > self.limits.max_output_bytes * 2 + 65536:
                raise ValueError("output archive too large")
            stream.seek(0)
            total, count = 0, 0
            with tarfile.open(fileobj=stream, mode="r:") as archive:
                for member in archive:
                    from pathlib import PurePosixPath

                    relative = PurePosixPath(member.name)
                    if member.isdir() and str(relative) == ".":
                        continue
                    count += 1
                    total += member.size
                    if (
                        not member.isfile()
                        or relative.is_absolute()
                        or len(relative.parts) != 1
                        or ".." in relative.parts
                    ):
                        raise ValueError("unsafe output archive member")
                    if count > 32 or total > self.limits.max_output_bytes:
                        raise ValueError("output artifact limit exceeded")
                    with archive.extractfile(member) as source:
                        (destination / relative.name).write_bytes(source.read())

    def run(
        self,
        *,
        source: str,
        card: dict,
        card_id: str,
        task,
        prepared: dict,
        directory: Path,
        partition="validation",
        timeout=None,
        cancel_event=None,
    ):
        errors = inspect_code(source)
        if errors:
            raise ValueError("; ".join(errors))
        image_id = self.preflight()
        directory.mkdir(parents=True, exist_ok=False)
        inputs, artifacts = directory / "input", directory / "output"
        inputs.mkdir()
        artifacts.mkdir()
        (inputs / "candidate.py").write_text(source, encoding="utf-8")
        shutil.copyfile(Path(__file__).with_name("worker.py"), inputs / "worker.py")
        training_file = "refit.csv" if partition == "external" and task.final_refit else "train.csv"
        evaluation_file = f"{partition}.csv"
        if "fold" in prepared:
            training_file = f"fold-{prepared['fold']}-train.csv"
            evaluation_file = f"fold-{prepared['fold']}-validation.csv"
        elif prepared["protocol"].get("folds") and partition != "validation" and training_file == "train.csv":
            training_file = "development.csv"
        shutil.copyfile(prepared["directory"] / training_file, inputs / "train.csv")
        shutil.copyfile(prepared["directory"] / evaluation_file, inputs / "evaluation.csv")
        config = {
            "card": card,
            "card_id": card_id,
            "kind": task.kind,
            "seed": task.seed,
            "split_id": prepared["protocol"]["id"],
            "partition": partition,
            "full_labeled_rows": len(prepared["y"]),
        }
        (inputs / "config.json").write_text(canonical(config), encoding="utf-8")
        for path in inputs.iterdir():
            path.chmod(0o444)
        inputs.chmod(0o555)
        name, container_id = "edma-" + uuid.uuid4().hex, None
        start, timed_out, cleanup, exit_code = time.monotonic(), False, False, -1
        timeout = min(timeout or self.limits.execution_seconds, self.limits.execution_seconds)
        resources = {
            "image_id": image_id,
            "limits": {"cpus": self.limits.cpus, "memory": self.limits.memory, "pids": self.limits.pids},
            "input_hashes": {p.name: file_hash(p) for p in inputs.iterdir()},
        }
        try:
            created = self.command(*self.create_arguments(name, inputs, image_id))
            if created.returncode:
                raise SandboxUnavailable("Container creation failed: " + created.stderr[-1000:])
            container_id = created.stdout.strip()
            import re

            if not re.fullmatch(r"[0-9a-f]{64}", container_id):
                raise SandboxUnavailable("Docker returned an invalid container identity")
            inspected = self.command("inspect", container_id)
            details = json.loads(inspected.stdout)[0]
            host = details["HostConfig"]
            memory_text = self.limits.memory.lower()
            factor = {"b": 1, "k": 1024, "m": 1024**2, "g": 1024**3}
            memory_bytes = (
                int(memory_text[:-1]) * factor[memory_text[-1]] if memory_text[-1] in factor else int(memory_text)
            )
            isolated = (
                host["NetworkMode"] == "none"
                and host["ReadonlyRootfs"]
                and not host["Privileged"]
                and details["Config"]["User"] == "65534:65534"
                and "ALL" in host["CapDrop"]
                and "no-new-privileges:true" in host["SecurityOpt"]
                and host["Memory"] == memory_bytes
                and host["NanoCpus"] == int(self.limits.cpus * 1e9)
                and host["PidsLimit"] == self.limits.pids
                and any(mount["Destination"] == "/input" and not mount["RW"] for mount in details["Mounts"])
            )
            if not isolated:
                raise SandboxUnavailable("Container isolation verification failed")
            resources["isolation_inspected"] = True
            started = self.command("start", container_id)
            if started.returncode:
                raise SandboxUnavailable("Container failed to start")
            with (directory / "stdout.log").open("wb") as stdout, (directory / "stderr.log").open("wb") as stderr:
                process = subprocess.Popen(
                    ["docker", "exec", container_id, "python", "-I", "/input/worker.py"],
                    env=self.environment(),
                    stdout=stdout,
                    stderr=stderr,
                )
                deadline = time.monotonic() + timeout
                while process.poll() is None:
                    if (
                        (cancel_event is not None and cancel_event.is_set())
                        or time.monotonic() >= deadline
                        or sum(p.stat().st_size for p in (directory / "stdout.log", directory / "stderr.log"))
                        > self.limits.max_output_bytes
                    ):
                        timed_out = True
                        self.command("kill", container_id)
                        try:
                            process.wait(timeout=10)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait(timeout=5)
                        break
                    time.sleep(0.05)
            details = json.loads(self.command("inspect", container_id).stdout)[0]
            exit_code = process.returncode
            resources["oom_killed"] = details["State"].get("OOMKilled", False)
            # PID 1 remains alive after worker exit, retaining tmpfs for collection.
            resources["output_copy_ok"] = False
            if not timed_out:
                self.collect_outputs(container_id, artifacts)
                resources["output_copy_ok"] = True
            if (
                sum((directory / name).stat().st_size for name in ("stdout.log", "stderr.log"))
                > self.limits.max_output_bytes
            ):
                exit_code = -1
            for path in artifacts.rglob("*"):
                if path.is_symlink() or not path.is_file() or path.stat().st_size > self.limits.max_output_bytes:
                    raise ValueError("invalid output artifact")
            if sum(p.stat().st_size for p in artifacts.iterdir()) > self.limits.max_output_bytes:
                raise ValueError("aggregate output exceeds limit")
        finally:
            removed = self.command("rm", "--force", container_id or name)
            cleanup = removed.returncode == 0
            resources["cleanup_complete"] = cleanup
            (directory / "runner.json").write_text(
                canonical(
                    {
                        "exit_code": exit_code,
                        "timed_out": timed_out,
                        "seconds": time.monotonic() - start,
                        "container_id": container_id,
                        **resources,
                    }
                ),
                encoding="utf-8",
            )
        if not cleanup:
            raise SandboxUnavailable("container cleanup uncertain; inspect runner.json before resuming")
        return Execution(
            directory, exit_code, time.monotonic() - start, timed_out, container_id, cleanup, True, resources
        )
