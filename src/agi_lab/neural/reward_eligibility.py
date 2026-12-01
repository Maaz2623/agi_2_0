"""Reward-modulated pair plasticity with synapse-local eligibility traces."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from .network import make_random_outgoing_graph
from .plasticity_network import _recall_once

REWARD_RULES = ("pair_stdp", "symmetric_hebb", "no_learning", "reward_mod_eligibility")


def eligibility_decay(delay_ms: float, tau_ms: float) -> float:
    if delay_ms < 0 or tau_ms <= 0 or not np.isfinite(delay_ms + tau_ms):
        raise ValueError("delay_ms must be non-negative and tau_ms positive/finite")
    return float(np.exp(-delay_ms / tau_ms))


def _projection_indices(
    graph: np.ndarray, source: np.ndarray, target: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    targets = graph[source]
    selected = np.isin(targets, target)
    if not selected.any():
        return np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64)
    rows = np.broadcast_to(source[:, None], targets.shape)[selected]
    slots = np.broadcast_to(np.arange(graph.shape[1]), targets.shape)[selected]
    return rows, slots


def _add_projection(
    values: np.ndarray,
    graph: np.ndarray,
    source: np.ndarray,
    target: np.ndarray,
    amount: float,
    *,
    lower: float | None = None,
    upper: float | None = None,
) -> int:
    rows, slots = _projection_indices(graph, source, target)
    if rows.size:
        updated = values[rows, slots] + amount
        if lower is not None and upper is not None:
            updated = np.clip(updated, lower, upper)
        values[rows, slots] = updated
    return int(rows.size)


def _paired_eligibility_update(
    trace: np.ndarray,
    graph: np.ndarray,
    source: np.ndarray,
    target: np.ndarray,
    magnitude: float,
) -> int:
    """Store signed local timing eligibility on both directions of a pair."""
    updates = _add_projection(trace, graph, source, target, magnitude)
    updates += _add_projection(trace, graph, target, source, -magnitude)
    return updates


def _paired_weight_update(
    weights: np.ndarray,
    graph: np.ndarray,
    source: np.ndarray,
    target: np.ndarray,
    magnitude: float,
    weight_min: float,
    weight_max: float,
) -> int:
    updates = _add_projection(weights, graph, source, target, magnitude, lower=weight_min, upper=weight_max)
    updates += _add_projection(weights, graph, target, source, -magnitude, lower=weight_min, upper=weight_max)
    return updates


def _hebbian_weight_update(
    weights: np.ndarray,
    graph: np.ndarray,
    source: np.ndarray,
    target: np.ndarray,
    magnitude: float,
    weight_min: float,
    weight_max: float,
) -> int:
    updates = _add_projection(weights, graph, source, target, magnitude, lower=weight_min, upper=weight_max)
    updates += _add_projection(weights, graph, target, source, magnitude, lower=weight_min, upper=weight_max)
    return updates


def simulate_delayed_reward_condition(
    *,
    population_size: int,
    seed: int,
    rule: str,
    reward_delay_ms: float = 0.0,
    out_degree: int = 32,
    event_group_fraction_of_excitatory: float = 0.05,
    training_repetitions: int = 50,
    training_lags_ms: tuple[float, ...] = (5.0, 15.0, 25.0),
    pair_learning_rate: float = 0.01,
    pair_tau_ms: float = 20.0,
    eligibility_tau_ms: float = 1000.0,
    reward_learning_rate: float = 1.0,
    scaling_time_constant_episodes: float | None = None,
    initial_weight: float = 0.35,
    weight_min: float = 0.05,
    weight_max: float = 0.70,
    excitatory_weight: float = 0.35,
    inhibitory_weight: float = 1.4,
    inhibitory_gain: float = 1.0,
    coupling_scale: float = 1.0,
    input_current: float = 6.0,
    cue_duration_ms: int = 40,
    recall_duration_ms: int = 100,
    readout_start_ms: int = 40,
    dt_ms: float = 1.0,
) -> dict[str, Any]:
    """Train a randomized sequence cycle using immediate or reward-gated plasticity."""
    if population_size < 100 or population_size % 5:
        raise ValueError("population_size must be >=100 and divisible by 5")
    if rule not in REWARD_RULES:
        raise ValueError(f"rule must be selected from {REWARD_RULES}")
    if out_degree < 1 or out_degree >= population_size:
        raise ValueError("out_degree must be in [1, population_size)")
    if not 0 < event_group_fraction_of_excitatory <= 0.1:
        raise ValueError("event group fraction must be in (0, 0.1]")
    if training_repetitions < 1 or not training_lags_ms:
        raise ValueError("training repetitions and lags must be non-empty")
    if min(pair_learning_rate, pair_tau_ms, eligibility_tau_ms, reward_learning_rate, dt_ms) <= 0:
        raise ValueError("learning constants and dt must be positive")
    if scaling_time_constant_episodes is not None and scaling_time_constant_episodes <= 0:
        raise ValueError("scaling_time_constant_episodes must be positive when enabled")
    if not weight_min <= initial_weight <= weight_max or weight_min >= weight_max:
        raise ValueError("initial weight must be within valid plastic bounds")
    if min(training_lags_ms) <= 0 or not np.isfinite((*training_lags_ms, reward_delay_ms)).all():
        raise ValueError("training lags and reward delay must be finite and positive/non-negative")
    if recall_duration_ms <= readout_start_ms or cue_duration_ms <= 0:
        raise ValueError("recall and cue durations are invalid")
    if rule != "reward_mod_eligibility" and reward_delay_ms != 0:
        raise ValueError("reward delays are only crossed for reward_mod_eligibility")

    started = time.perf_counter()
    rng = np.random.default_rng(seed)
    graph = make_random_outgoing_graph(population_size, out_degree, seed)
    n_exc = population_size * 4 // 5
    event_count = max(1, round(n_exc * event_group_fraction_of_excitatory))
    event_cells = rng.permutation(n_exc)
    groups = [event_cells[i * event_count : (i + 1) * event_count] for i in range(4)]
    cycle = rng.permutation(4)
    reverse_cycle = np.r_[cycle[0], cycle[:0:-1]]
    weights = np.full(graph.shape, excitatory_weight, dtype=np.float32)
    event_sources = np.concatenate(groups)
    event_targets = event_sources
    source_targets = graph[event_sources]
    plastic_mask = np.isin(source_targets, event_targets)
    plastic_rows = np.broadcast_to(event_sources[:, None], source_targets.shape)[plastic_mask]
    plastic_slots = np.broadcast_to(np.arange(out_degree), source_targets.shape)[plastic_mask]
    weights[plastic_rows, plastic_slots] = initial_weight
    plastic_targets = graph[plastic_rows, plastic_slots]
    target_edge_counts = np.bincount(plastic_targets, minlength=population_size)
    target_initial_sums = target_edge_counts.astype(np.float64) * initial_weight
    eligibility = np.zeros_like(weights)

    training_updates = 0
    total_abs_eligibility_at_reward = 0.0
    reward_events = 0
    for repetition in range(training_repetitions):
        lag = training_lags_ms[repetition % len(training_lags_ms)]
        pair_strength = pair_learning_rate * float(np.exp(-lag / pair_tau_ms))
        # Equal lags make the forward and reverse sequence exposure a matched pair.
        for sequence, reward in ((cycle, 1.0), (reverse_cycle, -1.0)):
            for transition_index, source_id in enumerate(sequence):
                target_id = int(sequence[(transition_index + 1) % sequence.size])
                source = groups[int(source_id)]
                target = groups[target_id]
                if rule == "pair_stdp":
                    training_updates += _paired_weight_update(
                        weights, graph, source, target, pair_strength, weight_min, weight_max
                    )
                elif rule == "symmetric_hebb":
                    training_updates += _hebbian_weight_update(
                        weights, graph, source, target, pair_strength, weight_min, weight_max
                    )
                elif rule == "reward_mod_eligibility":
                    # Older event-pair traces decay as the sequence continues.
                    eligibility[plastic_rows, plastic_slots] *= eligibility_decay(lag, eligibility_tau_ms)
                    training_updates += _paired_eligibility_update(
                        eligibility, graph, source, target, pair_strength
                    )
                elif rule != "no_learning":
                    raise ValueError(f"rule must be selected from {REWARD_RULES}")

            if rule == "reward_mod_eligibility":
                eligibility[plastic_rows, plastic_slots] *= eligibility_decay(reward_delay_ms, eligibility_tau_ms)
                trace_values = eligibility[plastic_rows, plastic_slots]
                total_abs_eligibility_at_reward += float(np.sum(np.abs(trace_values)))
                reward_events += 1
                weights[plastic_rows, plastic_slots] = np.clip(
                    weights[plastic_rows, plastic_slots] + reward_learning_rate * reward * trace_values,
                    weight_min,
                    weight_max,
                )
                eligibility[plastic_rows, plastic_slots] = 0.0
            if scaling_time_constant_episodes is not None:
                # Slow multiplicative scaling of task-specific excitatory input sums.
                # This is synaptic normalization, not firing-rate feedback.
                target_sums = np.bincount(
                    plastic_targets,
                    weights=weights[plastic_rows, plastic_slots],
                    minlength=population_size,
                )
                correction = 1.0 - float(np.exp(-1.0 / scaling_time_constant_episodes))
                desired_sums = target_sums + correction * (target_initial_sums - target_sums)
                factors = np.ones(population_size, dtype=np.float64)
                nonzero = target_sums > 0
                factors[nonzero] = desired_sums[nonzero] / target_sums[nonzero]
                weights[plastic_rows, plastic_slots] = np.clip(
                    weights[plastic_rows, plastic_slots] * factors[plastic_targets],
                    weight_min,
                    weight_max,
                )

    original_successor = {int(cycle[i]): int(cycle[(i + 1) % 4]) for i in range(4)}
    reverse_successor = {int(reverse_cycle[i]): int(reverse_cycle[(i + 1) % 4]) for i in range(4)}
    rewarded_counts = np.zeros((4, 4), dtype=np.int64)
    for mapping, reward in ((original_successor, 1), (reverse_successor, -1)):
        for source_id, target_id in mapping.items():
            rewarded_counts[source_id, target_id] += reward * training_repetitions
    table_prediction = np.argmax(rewarded_counts, axis=1)
    table_accuracy = float(np.mean([table_prediction[i] == original_successor[i] for i in range(4)]))

    recall_args = {
        "graph": graph, "weights": weights, "groups": groups,
        "population_size": population_size, "input_current": input_current,
        "cue_duration_ms": cue_duration_ms, "recall_duration_ms": recall_duration_ms,
        "readout_start_ms": readout_start_ms, "excitatory_weight": excitatory_weight,
        "inhibitory_weight": inhibitory_weight, "inhibitory_gain": inhibitory_gain,
        "coupling_scale": coupling_scale, "dt_ms": dt_ms,
    }
    outputs = []
    correct = 0
    for cue_id in range(4):
        response = _recall_once(**recall_args, cue_id=cue_id)
        outputs.append(response)
        correct += int(response["predicted_group"] == original_successor[cue_id])

    forward_weight_means = []
    reverse_weight_means = []
    for source_id, target_id in original_successor.items():
        rows, slots = _projection_indices(graph, groups[source_id], groups[target_id])
        if rows.size:
            forward_weight_means.extend(weights[rows, slots].tolist())
        rows, slots = _projection_indices(graph, groups[target_id], groups[source_id])
        if rows.size:
            reverse_weight_means.extend(weights[rows, slots].tolist())
    mean_forward = float(np.mean(forward_weight_means)) if forward_weight_means else initial_weight
    mean_reverse = float(np.mean(reverse_weight_means)) if reverse_weight_means else initial_weight

    plastic_weights = weights[plastic_rows, plastic_slots]
    all_outputs = outputs
    total_neuron_steps = sum(int(x["neuron_steps"]) for x in outputs)
    elapsed = max(time.perf_counter() - started, 1e-12)
    return {
        "rule": rule,
        "population_size": population_size,
        "edge_count": int(graph.size),
        "event_group_size": event_count,
        "cycle": [int(x) for x in cycle],
        "reward_delay_ms": reward_delay_ms,
        "training_successor_accuracy": correct / 4.0,
        "transition_frequency_accuracy": table_accuracy,
        "mean_successor_response_margin_hz": float(np.mean([
            float(np.max(x["candidate_rates_hz"])) - float(np.partition(x["candidate_rates_hz"], -2)[-2])
            for x in outputs
        ])),
        "mean_forward_transition_weight": mean_forward,
        "mean_reverse_transition_weight": mean_reverse,
        "directed_transition_weight_separation": mean_forward - mean_reverse,
        "eligibility_abs_sum_per_reward_event": total_abs_eligibility_at_reward / max(reward_events, 1),
        "reward_event_count": reward_events,
        "homeostatic_scaling_enabled": int(scaling_time_constant_episodes is not None),
        "mean_abs_event_input_sum_error": float(np.mean(np.abs(
            np.bincount(plastic_targets, weights=plastic_weights, minlength=population_size)
            - target_initial_sums
        ))),
        "plastic_weight_lower_bound_fraction": float(np.mean(plastic_weights <= weight_min + 1e-7)) if plastic_weights.size else 0.0,
        "plastic_weight_upper_bound_fraction": float(np.mean(plastic_weights >= weight_max - 1e-7)) if plastic_weights.size else 0.0,
        "mean_excitatory_rate_hz": float(np.mean([x["excitatory_rate_hz"] for x in all_outputs])),
        "mean_inhibitory_rate_hz": float(np.mean([x["inhibitory_rate_hz"] for x in all_outputs])),
        "mean_recruitment_fraction": float(np.mean([x["recruitment_fraction"] for x in all_outputs])),
        "mean_rate_cv_squared_10ms": float(np.mean([x["rate_cv_squared_10ms"] for x in all_outputs])),
        "max_abs_voltage": max(float(x["max_abs_voltage"]) for x in all_outputs),
        "finite_failures": sum(int(x["finite_failures"]) for x in all_outputs)
        + int(np.count_nonzero(~np.isfinite(weights))),
        "training_edge_updates": training_updates,
        "elapsed_seconds": elapsed,
        "neuron_steps": total_neuron_steps,
        "neuron_steps_per_second": total_neuron_steps / elapsed,
    }
