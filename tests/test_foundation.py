from __future__ import annotations

import json
import os
import random
from pathlib import Path
import subprocess
import sys

import pytest

from agi_lab.benchmark import BenchmarkSpec, evaluate_benchmark
from agi_lab.config import RunConfig, load_config
from agi_lab.runtime import seed_everything
from agi_lab.runner import run_experiment


def test_config_load_and_validation(tmp_path: Path) -> None:
    path = tmp_path / "run.toml"
    path.write_text('experiment_id="E1"\nhypothesis="h"\ncallable="agi_lab.examples:smoke"\nseed=3\n', encoding="utf-8")
    assert load_config(path).seed == 3
    path.write_text('experiment_id="../bad"\nhypothesis="h"\ncallable="m:f"\nseed=3\n', encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(path)


def test_seed_repeats_python_random_stream() -> None:
    seed_everything(123)
    first = [random.random() for _ in range(4)]
    seed_everything(123)
    assert [random.random() for _ in range(4)] == first


def test_runner_writes_integrated_run_record_and_metrics(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"version": 1}', encoding="utf-8")
    cfg = RunConfig("EINT", "integration hypothesis", "agi_lab.examples:smoke", 17, {"draws": 5}, str(manifest), str(tmp_path))
    run_dir = run_experiment(cfg)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    events = [json.loads(line) for line in (run_dir / "metrics.jsonl").read_text(encoding="utf-8").splitlines()]
    assert record["status"] == "completed"
    assert record["metric_events"] == 5
    assert len(events) == 5
    assert record["environment"]["python"]
    assert record["environment"]["code_revision"]
    assert "gpu" not in record["environment"]
    assert record["config"]["data_manifest"]["sha256"]
    assert record["resources"]["wall_seconds"] >= 0


def test_runner_preserves_failure_record(tmp_path: Path) -> None:
    cfg = RunConfig("EFAIL", "failure path", "no_such_module:run", 1, {}, None, str(tmp_path))
    with pytest.raises(ModuleNotFoundError):
        run_experiment(cfg)
    records = list(tmp_path.glob("*/run.json"))
    assert json.loads(records[0].read_text(encoding="utf-8"))["status"] == "failed"


def test_cli_runs_config_end_to_end(tmp_path: Path) -> None:
    config_path = tmp_path / "cli.toml"
    output_root = (tmp_path / "cli-runs").as_posix()
    config_path.write_text(
        f'experiment_id = "ECLI"\nhypothesis = "CLI integration"\ncallable = "agi_lab.examples:smoke"\nseed = 9\noutput_root = "{output_root}"\n[parameters]\ndraws = 3\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    source = str(Path(__file__).resolve().parents[1] / "src")
    env["PYTHONPATH"] = source + os.pathsep + env.get("PYTHONPATH", "")
    completed = subprocess.run(
        [sys.executable, "-m", "agi_lab.cli", "run", str(config_path)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert completed.returncode == 0, completed.stderr
    result = json.loads(completed.stdout)
    record = json.loads(Path(result["record"]).read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["metric_events"] == 3


def test_benchmark_harness_aggregates_and_slices(tmp_path: Path) -> None:
    manifest = tmp_path / "data.json"
    manifest.write_text('{"source": "synthetic test fixture"}', encoding="utf-8")
    spec = BenchmarkSpec(
        "BUNIT", "Check aggregation", "Mean numeric metrics by topic slice", str(manifest),
        "validation", {"loss": "minimize"}, {"name": "reference", "parameters": 0, "metrics": {"loss": 2.5}},
    )
    rows = [
        {"metrics": {"loss": 1.0}, "slices": {"topic": "A"}},
        {"metrics": {"loss": 3.0}, "slices": {"topic": "A"}},
        {"metrics": {"loss": 2.0}, "slices": {"topic": "B"}},
    ]
    path = evaluate_benchmark(spec, lambda: rows, tmp_path / "benchmarks")
    result = json.loads(path.read_text(encoding="utf-8"))
    assert result["sample_count"] == 3
    assert result["aggregate"]["loss"] == {"count": 3, "mean": 2.0}
    assert result["slices"]["topic=A"]["loss"]["mean"] == 2.0
    assert result["baseline"]["name"] == "reference"
    assert result["baseline_comparison"]["loss"]["improved"] is True


def test_benchmark_harness_records_failure(tmp_path: Path) -> None:
    manifest = tmp_path / "data.json"
    manifest.write_text("{}", encoding="utf-8")
    spec = BenchmarkSpec("BFAIL", "Failure record", "Raise during evaluation", str(manifest), "validation", {}, {})

    def fail():
        raise RuntimeError("evaluation failed")

    with pytest.raises(RuntimeError):
        evaluate_benchmark(spec, fail, tmp_path / "benchmarks")
    record = json.loads(next((tmp_path / "benchmarks").glob("*.json")).read_text(encoding="utf-8"))
    assert record["status"] == "failed"
    assert record["error"]["message"] == "evaluation failed"


def test_large_scale_record_and_metric_throughput(tmp_path: Path) -> None:
    """Stress 256 independent runs and 65,536 metric events end-to-end."""
    for index in range(256):
        cfg = RunConfig(f"ESCALE{index:04d}", "runner scale check", "agi_lab.examples:smoke", index, {"draws": 256}, None, str(tmp_path))
        run_dir = run_experiment(cfg)
        record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
        assert record["status"] == "completed"
        assert record["metric_events"] == 256
    assert len(list(tmp_path.glob("*/run.json"))) == 256
    assert len(list(tmp_path.glob("*/metrics.jsonl"))) == 256
