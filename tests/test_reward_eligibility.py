from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from agi_lab.config import load_config
from agi_lab.neural.reward_eligibility import (
    _paired_eligibility_update,
    eligibility_decay,
    simulate_delayed_reward_condition,
)
from agi_lab.runner import run_experiment


def test_eligibility_decay_matches_exponential_trace() -> None:
    assert eligibility_decay(1000, 1000) == pytest.approx(np.exp(-1))


def test_pair_eligibility_has_opposite_directional_signs() -> None:
    graph = np.array([[1], [0], [3], [2]], dtype=np.int32)
    groups = [np.array([i], dtype=np.int64) for i in range(4)]
    trace = np.zeros_like(graph, dtype=np.float32)
    updates = _paired_eligibility_update(trace, graph, groups[0], groups[1], 0.2)
    assert updates == 2
    assert trace[0, 0] == pytest.approx(0.2)
    assert trace[1, 0] == pytest.approx(-0.2)


def test_reward_condition_is_seeded_bounded_and_finite() -> None:
    kwargs = dict(
        population_size=1000, seed=73, rule="reward_mod_eligibility", reward_delay_ms=1000,
        out_degree=16, training_repetitions=2, cue_duration_ms=6, recall_duration_ms=30,
        readout_start_ms=6,
    )
    first = simulate_delayed_reward_condition(**kwargs)
    second = simulate_delayed_reward_condition(**kwargs)
    assert first["cycle"] == second["cycle"]
    assert first["training_successor_accuracy"] == second["training_successor_accuracy"]
    assert first["finite_failures"] == 0
    assert first["reward_event_count"] == 4
    assert 0 <= first["plastic_weight_lower_bound_fraction"] <= 1
    assert 0 <= first["plastic_weight_upper_bound_fraction"] <= 1


def test_matched_forward_reverse_pair_stdp_updates_cancel() -> None:
    result = simulate_delayed_reward_condition(
        population_size=1000, seed=73, rule="pair_stdp", out_degree=16,
        training_repetitions=2, cue_duration_ms=6, recall_duration_ms=30,
        readout_start_ms=6,
    )
    assert result["directed_transition_weight_separation"] == pytest.approx(0.0)
    assert result["mean_forward_transition_weight"] == pytest.approx(0.35)
    assert result["mean_reverse_transition_weight"] == pytest.approx(0.35)


def test_delayed_reward_smoke_records_expected_conditions(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "plasticity_delayed_reward_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == 7
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] > 0


def test_homeostatic_scaling_smoke_records_scaling_ablation(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "plasticity_homeostatic_scaling_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == 4
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] > 0


