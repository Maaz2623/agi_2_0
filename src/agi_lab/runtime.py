"""Seed management and environment/resource metadata."""

from __future__ import annotations

import importlib.metadata
import hashlib
import os
import platform
import random
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path
from typing import Any


def seed_everything(seed: int) -> dict[str, Any]:
    random.seed(seed)
    seeded = {"python_random": True, "seed": seed, "optional_backends": {}}
    try:
        import numpy  # type: ignore[import-not-found]
    except ImportError:
        pass
    else:
        numpy.random.seed(seed)
        seeded["optional_backends"]["numpy"] = True
    return seeded


@lru_cache(maxsize=1)
@lru_cache(maxsize=1)
def environment_info() -> dict[str, Any]:
    try:
        import psutil  # type: ignore[import-not-found]
    except ImportError:
        memory = {"available": False, "note": "Install optional psutil for process/RAM sampling."}
    else:
        vm = psutil.virtual_memory()
        memory = {"available": True, "total_bytes": vm.total, "available_bytes": vm.available}
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=2, check=False
        )
        code_revision = revision.stdout.strip() if revision.returncode == 0 else None
        dirty = None
        if code_revision:
            status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, timeout=2, check=False)
            dirty = bool(status.stdout.strip())
    except (OSError, subprocess.TimeoutExpired):
        code_revision, dirty = None, None
    if code_revision is None:
        project_root = Path(__file__).resolve().parents[2]
        digest = hashlib.sha256()
        ignored = {".git", ".venv", "__pycache__", ".pytest_cache", "runs", "raw", "processed"}
        for source in sorted(project_root.rglob("*")):
            if not source.is_file() or any(part in ignored for part in source.relative_to(project_root).parts):
                continue
            digest.update(source.relative_to(project_root).as_posix().encode("utf-8"))
            try:
                digest.update(source.read_bytes())
            except OSError:
                continue
        code_revision = f"sha256:{digest.hexdigest()}"
    try:
        package_version = importlib.metadata.version("agi-lab")
    except importlib.metadata.PackageNotFoundError:
        package_version = "source-tree"
    package_versions: dict[str, str | None] = {}
    for package in ("agi-lab", "numpy", "psutil", "pytest"):
        try:
            package_versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            package_versions[package] = None
    return {
        "code_revision": code_revision,
        "working_tree_dirty": dirty,
        "package_version": package_version,
        "software": {"python": platform.python_version(), "packages": package_versions},
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "ram": memory,
    }


class ResourceSampler:
    """Lightweight sampling; psutil enables process CPU and RSS measurements."""

    def __init__(self) -> None:
        self.started = time.perf_counter()
        self._psutil = None
        self._process = None
        try:
            import psutil  # type: ignore[import-not-found]
        except ImportError:
            pass
        else:
            self._psutil = psutil
            self._process = psutil.Process()
            self._process.cpu_percent(None)
        self.peak_rss = 0
        self.peak_cpu_percent = 0.0

    def sample(self) -> dict[str, Any]:
        sample: dict[str, Any] = {"available": self._process is not None}
        if self._process is None:
            sample["process_note"] = "Install optional psutil for CPU/RAM sampling."
        else:
            try:
                rss = self._process.memory_info().rss
                cpu = self._process.cpu_percent(None)
            except self._psutil.Error:  # type: ignore[union-attr]
                sample["process_error"] = "process sampling failed"
            else:
                self.peak_rss = max(self.peak_rss, rss)
                self.peak_cpu_percent = max(self.peak_cpu_percent, cpu)
                sample.update({"rss_bytes": rss, "cpu_percent": cpu})
        return sample

    def summary(self) -> dict[str, Any]:
        return {
            "wall_seconds": time.perf_counter() - self.started,
            "peak_rss_bytes": self.peak_rss if self._process else None,
            "peak_cpu_percent": self.peak_cpu_percent if self._process else None,
            "process_sampling_available": self._process is not None,
        }
