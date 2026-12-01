from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from agi_lab.config import load_config
from agi_lab.neural.plasticity_network import _train_cycle, simulate_recurrent_association
from agi_lab.runner import run_experiment


def test_pair_stdp_potentiates_forward_and_depresses_reverse_edges() -> None:
    graph = np.array([[1], [0], [3], [2]], dtype=np.int32)
    groups = [np.array([i], dtype=np.int64) for i in range(4)]
    cycle = np.array([0, 1, 2, 3])
    weights = np.full(graph.shape, 0.35, dtype=np.float32)
    _train_cycle(
        graph=graph,
        weights=weights,
        groups=groups,
        cycle=cycle,
        rule="pair_stdp",
        repetitions=1,
        lags_ms=(5.0,),
        learning_rate=0.01,
        tau_ms=20.0,
        weight_min=0.05,
        weight_max=0.70,
    )
    assert weights[0, 0] > 0.35
    assert weights[1, 0] < 0.35


def test_symmetric_hebb_and_no_learning_controls() -> None:
    graph = np.array([[1], [0], [3], [2]], dtype=np.int32)
    groups = [np.array([i], dtype=np.int64) for i in range(4)]
    cycle = np.array([0, 1, 2, 3])
    hebb = np.full(graph.shape, 0.35, dtype=np.float32)
    frozen = hebb.copy()
    args = dict(
        graph=graph, groups=groups, cycle=cycle, repetitions=1, lags_ms=(5.0,),
        learning_rate=0.01, tau_ms=20.0, weight_min=0.05, weight_max=0.70,
    )
    _train_cycle(weights=hebb, rule="symmetric_hebb", **args)
    _train_cycle(weights=frozen, rule="no_learning", **args)
    assert hebb[0, 0] > 0.35 and hebb[1, 0] > 0.35
    assert np.all(frozen == 0.35)


def test_large_network_component_is_seeded_bounded_and_stable() -> None:
    kwargs = dict(
        population_size=1000, seed=23, rule="pair_stdp", out_degree=16,
        training_repetitions=2, interference_repetitions=1, recall_duration_ms=30,
        cue_duration_ms=6, readout_start_ms=6,
    )
    first = simulate_recurrent_association(**kwargs)
    second = simulate_recurrent_association(**kwargs)
    assert first["cycle"] == second["cycle"]
    assert first["training_successor_accuracy"] == second["training_successor_accuracy"]
    assert first["finite_failures"] == 0
    assert 0 <= first["plastic_weight_lower_bound_fraction"] <= 1
    assert 0 <= first["plastic_weight_upper_bound_fraction"] <= 1
    assert first["transition_frequency_accuracy"] == 1.0


def test_recurrent_association_records_run_and_metrics(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "plasticity_recurrent_association_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == 3
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] > 0
