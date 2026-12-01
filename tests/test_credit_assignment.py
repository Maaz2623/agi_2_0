from __future__ import annotations

import inspect

import numpy as np

from agi_lab.neural.credit_assignment_experiment import (
    _update_trace,
    draw_binary_reward,
    generate_reward_mapping,
    run_contextual_reward_credit_assignment,
    simulate_policy_gradient_condition,
    simulate_spiking_condition,
)


def test_reward_mapping_is_deterministic_and_seed_specific() -> None:
    first = generate_reward_mapping(41, 8, 4)
    repeated = generate_reward_mapping(41, 8, 4)
    other = generate_reward_mapping(42, 8, 4)
    np.testing.assert_array_equal(first, repeated)
    assert not np.array_equal(first, other)
    assert np.all((first >= 0) & (first < 4))


def test_environment_exposes_only_scalar_reward_and_trace_decays() -> None:
    mapping = np.array([1, 0], dtype=np.int64)
    reward_rng = np.random.default_rng(19)
    assert draw_binary_reward(0, 1, mapping, reward_rng, 1.0, 0.0) == 1.0
    assert draw_binary_reward(0, 0, mapping, reward_rng, 1.0, 0.0) == -1.0
    assert "optimal_actions" not in inspect.signature(simulate_spiking_condition).parameters
    assert "heldout_optimal_actions" not in inspect.signature(simulate_policy_gradient_condition).parameters

    eligibility = np.array([1.0], dtype=np.float64)
    trace_time = np.array([0], dtype=np.int64)
    changed = _update_trace(
        eligibility, trace_time, 100, np.array([0]), np.array([0.5]), 1000.0
    )
    assert changed == 1
    assert np.isclose(eligibility[0], np.exp(-0.1) + 0.5)
    assert trace_time[0] == 100


def test_runner_smoke_completes_neural_and_non_neural_methods() -> None:
    parameters = {
        "population_sizes": [200],
        "seeds": [11],
        "methods": [
            "no_learning", "local_raw_reward_eligibility", "local_context_rpe_eligibility",
            "local_reward_no_trace", "reinforce_context_rpe", "tabular_context_action_value",
        ],
        "reward_delays_ms": [0.0, 20.0],
        "context_count": 2,
        "action_count": 2,
        "training_choices": 8,
        "heldout_probes_per_context": 2,
        "distractor_pulses": 2,
        "event_group_fraction_of_excitatory": 0.04,
        "out_degree": 32,
        "context_action_fanout": 8,
        "token_duration_ms": 6,
        "action_window_ms": 6,
        "input_current": 12.0,
        "action_bias_current": 8.0,
        "readout_temperature": 0.05,
        "synaptic_readout_gain": 1.0,
        "eligibility_tau_ms": 100.0,
        "critic_learning_rate": 0.05,
        "local_learning_rate": 0.005,
        "weight_min": 0.05,
        "weight_max": 0.70,
        "initial_weight": 0.35,
        "excitatory_weight": 0.7,
        "inhibitory_weight": 1.4,
        "inhibitory_gain": 0.5,
        "coupling_scale": 1.0,
        "dt_ms": 1.0,
    }
    events: list[tuple[str, float, dict[str, object]]] = []

    def emit(name: str, value: float, *, step: int, **dimensions: object) -> None:
        events.append((name, value, {"step": step, **dimensions}))

    result = run_contextual_reward_credit_assignment(parameters=parameters, seed=7, emit_metric=emit)
    assert result["condition_count"] == 12
    assert result["condition_failures"] == 0
    assert result["status"] == "completed"
    assert result["total_neuron_steps"] > 0
    accuracy_events = [event for event in events if event[0] == "heldout_optimal_action_accuracy"]
    assert len(accuracy_events) == 12
    assert all(0.0 <= event[1] <= 1.0 for event in accuracy_events)
