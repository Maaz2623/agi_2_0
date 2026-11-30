"""Experiment execution and durable structured run records."""

from __future__ import annotations

import importlib
import hashlib
import json
import logging
import os
import platform
import socket
import subprocess
import sys
import time
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .config import RunConfig
from .runtime import ResourceSampler, environment_info, seed_everything

logger = logging.getLogger("agi_lab")


def _json_default(value: Any) -> str:
    return repr(value)


def _write_json(path: Path, value: dict[str, Any]) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, default=_json_default) + "\n", encoding="utf-8")
    os.replace(temp, path)


def _resolve(target: str) -> Callable[..., Any]:
    module_name, function_name = target.split(":", 1)
    module = importlib.import_module(module_name)
    function = getattr(module, function_name)
    if not callable(function):
        raise TypeError(f"Configured experiment target is not callable: {target}")
    return function


def run_experiment(config: RunConfig, *, config_path: str | Path | None = None) -> Path:
    manifest_path = Path(config.data_manifest).resolve() if config.data_manifest else None
    if manifest_path is not None and not manifest_path.is_file():
        raise FileNotFoundError(f"Configured data manifest does not exist: {manifest_path}")
    manifest_metadata = None
    if manifest_path is not None:
        manifest_metadata = {
            "path": str(manifest_path),
            "sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        }
    root = Path(config.output_root)
    root.mkdir(parents=True, exist_ok=True)
    run_id = f"{config.experiment_id}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:8]}"
    run_dir = root / run_id
    run_dir.mkdir()
    metrics_path = run_dir / "metrics.jsonl"
    record: dict[str, Any] = {
        "schema_version": 1,
        "run_id": run_id,
        "experiment_id": config.experiment_id,
        "hypothesis": config.hypothesis,
        "status": "running",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "host": socket.gethostname(),
        "config": {
            "callable": config.callable,
            "seed": config.seed,
            "parameters": config.parameters,
            "data_manifest": manifest_metadata,
            "output_root": config.output_root,
            "source_file": str(Path(config_path).resolve()) if config_path else None,
        },
        "environment": environment_info(),
        "command": subprocess.list2cmdline([sys.executable, *sys.argv]),
        "artifacts": {"metrics": str(metrics_path)},
        "baseline_comparison": None,
    }
    sampler = ResourceSampler()
    _write_json(run_dir / "run.json", record)
    try:
        seed_record = seed_everything(config.seed)
        experiment = _resolve(config.callable)
        event_count = 0

        with metrics_path.open("a", encoding="utf-8") as metric_stream:
            def emit_metric(name: str, value: Any, step: int | None = None, **metadata: Any) -> None:
                nonlocal event_count
                if not isinstance(name, str) or not name:
                    raise ValueError("Metric name must be a non-empty string")
                event = {"time": datetime.now(timezone.utc).isoformat(), "name": name, "value": value, "step": step, **metadata}
                metric_stream.write(json.dumps(event, sort_keys=True, default=_json_default) + "\n")
                event_count += 1
                sampler.sample()

            logger.info("Starting %s", run_id)
            result = experiment(parameters=config.parameters, seed=config.seed, emit_metric=emit_metric)
            sampler.sample()
        record.update({
            "status": "completed",
            "seed_record": seed_record,
            "result": result,
            "metric_events": event_count,
            "resources": sampler.summary(),
            "finished_at": datetime.now(timezone.utc).isoformat(),
        })
    except BaseException as exc:
        record["artifacts"]["metrics_sha256"] = hashlib.sha256(metrics_path.read_bytes()).hexdigest() if metrics_path.exists() else None
        record.update({
            "status": "failed",
            "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
            "resources": sampler.summary(),
            "finished_at": datetime.now(timezone.utc).isoformat(),
        })
        _write_json(run_dir / "run.json", record)
        raise
    record["artifacts"]["metrics_sha256"] = hashlib.sha256(metrics_path.read_bytes()).hexdigest()
    _write_json(run_dir / "run.json", record)
    logger.info("Completed %s", run_id)
    return run_dir
