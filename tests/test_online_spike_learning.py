from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from agi_lab.config import load_config
from agi_lab.neural.online_spike_experiment import (
    generate_transition_source,
    sample_transition_examples,
    simulate_online_spike_condition,
)
from agi_lab.runner import run_experiment


def test_seed_generated_transition_sources_are_normalized_and_distinct() -> None:
    first, first_dominant = generate_transition_source(101, 8)
    second, second_dominant = generate_transition_source(102, 8)
    assert np.allclose(first.sum(axis=1), 1.0)
    assert np.all(np.diag(first) == 0.0)
    assert not np.array_equal(first_dominant, second_dominant)


def test_sampled_examples_reproduce_for_seed_and_are_not_model_rules() -> None:
    matrix, _ = generate_transition_source(201, 5)
    first = sample_transition_examples(matrix, 32, 202)
    second = sample_transition_examples(matrix, 32, 202)
    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])
    assert np.all(first[0] != first[1])


def test_online_pair_and_reward_rules_update_only_bounded_weights() -> None:
    matrix, _ = generate_transition_source(301, 4)
    train = sample_transition_examples(matrix, 16, 302)
    test = sample_transition_examples(matrix, 12, 303)
    kwargs = dict(
        population_size=1000, seed=304, reward_delay_ms=0, vocabulary_size=4,
        training_examples=train, test_examples=test, out_degree=16,
        event_group_fraction_of_excitatory=0.05, token_duration_ms=8,
        readout_duration_ms=8, input_current=12.0, excitatory_weight=0.7,
        inhibitory_gain=0.5, pair_learning_rate=0.005, reward_learning_rate=1.0,
    )
    pair = simulate_online_spike_condition(rule="online_pair_stdp", **kwargs)
    reward = simulate_online_spike_condition(rule="online_reward_eligibility", **kwargs)
    assert pair["finite_failures"] == reward["finite_failures"] == 0
    assert pair["plastic_weight_mean_abs_change"] > 0
    assert reward["plastic_weight_mean_abs_change"] > 0
    assert reward["reward_event_count"] == len(train[0])
    assert 0 <= pair["plastic_weight_lower_bound_fraction"] <= 1
    assert 0 <= pair["plastic_weight_upper_bound_fraction"] <= 1


def test_online_spike_smoke_writes_expected_conditions(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "plasticity_online_spike_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == 5
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] > 0
