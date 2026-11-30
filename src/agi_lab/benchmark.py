"""Task-agnostic benchmark aggregation and durable result records."""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from .runtime import environment_info


@dataclass(frozen=True)
class BenchmarkSpec:
    benchmark_id: str
    question: str
    protocol: str
    data_manifest: str
    split: str
    metric_directions: dict[str, str]
    baseline: dict[str, Any]


def evaluate_benchmark(
    spec: BenchmarkSpec,
    evaluate: Callable[[], Iterable[Mapping[str, Any]]],
    output_root: str | Path = "runs/benchmarks",
) -> Path:
    """Evaluate caller-provided rows with numeric metrics and optional named slices.

    Each row has ``metrics`` (numeric values) and optional ``slices`` (string labels).
    The framework does not choose a task, prompt, target, or scoring rule.
    """
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", spec.benchmark_id):
        raise ValueError("benchmark_id must contain only letters, digits, '.', '_' or '-' ")
    if not spec.question.strip() or not spec.protocol.strip() or not spec.split.strip():
        raise ValueError("question, protocol, and split must be documented")
    manifest = Path(spec.data_manifest).resolve()
    if not manifest.is_file():
        raise FileNotFoundError(f"Benchmark data manifest does not exist: {manifest}")
    for name, direction in spec.metric_directions.items():
        if direction not in {"minimize", "maximize"}:
            raise ValueError(f"Invalid direction for metric {name!r}: {direction!r}")

    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)
    record_path = root / f"{spec.benchmark_id}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.json"
    started = time.perf_counter()
    metric_values: dict[str, list[float]] = {}
    slices: dict[str, dict[str, list[float]]] = {}
    samples = 0
    try:
        for row in evaluate():
            if not isinstance(row, Mapping) or not isinstance(row.get("metrics"), Mapping):
                raise ValueError("Each evaluation row must contain a metrics mapping")
            sample_metrics = row["metrics"]
            labels = row.get("slices", {})
            if not isinstance(labels, Mapping):
                raise ValueError("row slices must be a mapping of dimension to label")
            for metric, raw_value in sample_metrics.items():
                if not isinstance(metric, str) or isinstance(raw_value, bool) or not isinstance(raw_value, (int, float)):
                    raise ValueError("Metric names must be strings and metric values must be numeric")
                value = float(raw_value)
                if not math.isfinite(value):
                    raise ValueError(f"Metric {metric!r} must be finite")
                metric_values.setdefault(metric, []).append(value)
                for dimension, label in labels.items():
                    if not isinstance(dimension, str) or not isinstance(label, (str, int, float, bool)):
                        raise ValueError("Slice dimensions must be strings and labels scalar")
                    key = f"{dimension}={label}"
                    slices.setdefault(key, {}).setdefault(metric, []).append(value)
            samples += 1
        if samples == 0:
            raise ValueError("Benchmark evaluator produced no samples")
    except Exception as exc:
        failure = {
            "schema_version": 1,
            "benchmark_id": spec.benchmark_id,
            "question": spec.question,
            "protocol": spec.protocol,
            "split": spec.split,
            "data_manifest": {"path": str(manifest), "sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()},
            "baseline": spec.baseline,
            "status": "failed",
            "sample_count_before_failure": samples,
            "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
            "environment": environment_info(),
            "duration_seconds": time.perf_counter() - started,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        _write_record(record_path, failure)
        raise

    def aggregate(values: dict[str, list[float]]) -> dict[str, dict[str, float | int]]:
        return {
            metric: {"count": len(items), "mean": sum(items) / len(items)}
            for metric, items in sorted(values.items())
        }

    aggregate_metrics = aggregate(metric_values)
    baseline_metrics = spec.baseline.get("metrics", {})
    comparison: dict[str, dict[str, float | bool]] = {}
    if isinstance(baseline_metrics, Mapping):
        for metric, baseline_value in baseline_metrics.items():
            if metric not in aggregate_metrics or metric not in spec.metric_directions:
                continue
            if isinstance(baseline_value, bool) or not isinstance(baseline_value, (int, float)):
                raise ValueError(f"Baseline metric {metric!r} must be numeric")
            observed = float(aggregate_metrics[metric]["mean"])
            baseline_number = float(baseline_value)
            delta = observed - baseline_number
            improvement = -delta if spec.metric_directions[metric] == "minimize" else delta
            comparison[metric] = {
                "observed": observed,
                "baseline": baseline_number,
                "delta_observed_minus_baseline": delta,
                "improved": improvement > 0,
            }

    record = {
        "schema_version": 1,
        "benchmark_id": spec.benchmark_id,
        "question": spec.question,
        "protocol": spec.protocol,
        "split": spec.split,
        "data_manifest": {"path": str(manifest), "sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()},
        "metric_directions": spec.metric_directions,
        "baseline": spec.baseline,
        "sample_count": samples,
        "aggregate": aggregate_metrics,
        "slices": {key: aggregate(values) for key, values in sorted(slices.items())},
        "baseline_comparison": comparison,
        "status": "completed",
        "environment": environment_info(),
        "duration_seconds": time.perf_counter() - started,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _write_record(record_path, record)
    return record_path


def _write_record(record_path: Path, record: dict[str, Any]) -> None:
    temp = record_path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(record_path)
