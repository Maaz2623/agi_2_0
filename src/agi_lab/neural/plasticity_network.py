"""Recurrent sequence-association task with local synaptic plasticity."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from .network import make_random_outgoing_graph, _population_rate_cv_squared

PLASTICITY_RULES = ("pair_stdp", "symmetric_hebb", "no_learning")


def _adjust_projection(
    weights: np.ndarray,
    graph: np.ndarray,
    source: np.ndarray,
    target: np.ndarray,
    delta: float,
    weight_min: float,
    weight_max: float,
) -> int:
    """Apply a bounded update only to existing edges between two event groups."""
    neighbors = graph[source]
    selected = np.isin(neighbors, target, assume_unique=False)
    if not selected.any():
        return 0
    rows = np.broadcast_to(source[:, None], neighbors.shape)[selected]
    slots = np.broadcast_to(np.arange(graph.shape[1]), neighbors.shape)[selected]
    cols = slots
    weights[rows, cols] = np.clip(weights[rows, cols] + delta, weight_min, weight_max)
    return int(rows.size)


def _train_cycle(
    *,
    graph: np.ndarray,
    weights: np.ndarray,
    groups: list[np.ndarray],
    cycle: np.ndarray,
    rule: str,
    repetitions: int,
    lags_ms: tuple[float, ...],
    learning_rate: float,
    tau_ms: float,
    weight_min: float,
    weight_max: float,
) -> int:
    """Apply pair updates from the observed event spike order; return edge updates."""
    updates = 0
    for repetition in range(repetitions):
        for index, source_id in enumerate(cycle):
            target_id = int(cycle[(index + 1) % cycle.size])
            source = groups[int(source_id)]
            target = groups[target_id]
            lag = lags_ms[(repetition * cycle.size + index) % len(lags_ms)]
            magnitude = learning_rate * float(np.exp(-lag / tau_ms))
            if rule == "pair_stdp":
                updates += _adjust_projection(weights, graph, source, target, magnitude, weight_min, weight_max)
                updates += _adjust_projection(weights, graph, target, source, -magnitude, weight_min, weight_max)
            elif rule == "symmetric_hebb":
                # Coactivity changes both directed contacts independent of order.
                updates += _adjust_projection(weights, graph, source, target, magnitude, weight_min, weight_max)
                updates += _adjust_projection(weights, graph, target, source, magnitude, weight_min, weight_max)
            elif rule != "no_learning":
                raise ValueError(f"rule must be selected from {PLASTICITY_RULES}")
    return updates


def _recall_once(
    *,
    graph: np.ndarray,
    weights: np.ndarray,
    groups: list[np.ndarray],
    cue_id: int,
    population_size: int,
    input_current: float,
    cue_duration_ms: int,
    recall_duration_ms: int,
    readout_start_ms: int,
    excitatory_weight: float,
    inhibitory_weight: float,
    inhibitory_gain: float,
    coupling_scale: float,
    dt_ms: float,
) -> dict[str, Any]:
    """Run a cue-only recurrent LIF recall and return activity/readout summaries."""
    n = population_size
    n_exc = n * 4 // 5
    excitatory = np.arange(n) < n_exc
    tau_m, tau_syn = 20.0, 5.0
    decay_m = np.exp(-dt_ms / tau_m)
    decay_syn = np.exp(-dt_ms / tau_syn)
    refractory_steps = max(1, round(2.0 / dt_ms))
    voltage = np.zeros(n, dtype=np.float64)
    current_e = np.zeros(n, dtype=np.float64)
    current_i = np.zeros(n, dtype=np.float64)
    refractory = np.zeros(n, dtype=np.int16)
    fired_any = np.zeros(n, dtype=bool)
    output_counts = np.zeros(len(groups), dtype=np.int64)
    bin_steps = max(1, round(10.0 / dt_ms))
    bin_counts = np.zeros(int(np.ceil(recall_duration_ms / (bin_steps * dt_ms))), dtype=np.float64)
    exc_spikes = inh_spikes = finite_failures = 0
    max_abs_voltage = 0.0

    for step in range(recall_duration_ms):
        current_e *= decay_syn
        current_i *= decay_syn
        active = refractory == 0
        external = np.zeros(n, dtype=np.float64)
        if step * dt_ms < cue_duration_ms:
            external[groups[cue_id]] = input_current
        voltage[active] = decay_m * voltage[active] + (1.0 - decay_m) * (
            current_e[active] - current_i[active] + external[active]
        )
        invalid = ~np.isfinite(voltage)
        if invalid.any():
            finite_failures += int(invalid.sum())
            voltage[invalid] = 0.0
        max_abs_voltage = max(max_abs_voltage, float(np.max(np.abs(voltage), initial=0.0)))
        fired = active & (voltage >= 1.0)
        indices = np.flatnonzero(fired)
        if indices.size:
            e_indices = indices[excitatory[indices]]
            i_indices = indices[~excitatory[indices]]
            if coupling_scale > 0:
                if e_indices.size:
                    np.add.at(current_e, graph[e_indices].reshape(-1), weights[e_indices].reshape(-1) * coupling_scale)
                if i_indices.size:
                    np.add.at(current_i, graph[i_indices].reshape(-1), inhibitory_weight * inhibitory_gain * coupling_scale)
            fired_any[indices] = True
            if step * dt_ms >= readout_start_ms:
                for group_id, group in enumerate(groups):
                    output_counts[group_id] += np.count_nonzero(np.isin(indices, group))
            exc_spikes += int(e_indices.size)
            inh_spikes += int(i_indices.size)
            voltage[indices] = 0.0
            refractory[indices] = refractory_steps
        refractory[refractory > 0] -= 1
        bin_counts[min(step // bin_steps, bin_counts.size - 1)] += indices.size

    candidates = [i for i in range(len(groups)) if i != cue_id]
    candidate_rates = output_counts[candidates] / max(len(groups[0]), 1)
    local_prediction = candidates[int(np.argmax(candidate_rates))]
    readout_ms = max(recall_duration_ms - readout_start_ms, dt_ms)
    return {
        "predicted_group": local_prediction,
        "candidate_rates_hz": candidate_rates * (1000.0 / readout_ms),
        "excitatory_rate_hz": exc_spikes * 1000.0 / (n_exc * recall_duration_ms * dt_ms),
        "inhibitory_rate_hz": inh_spikes * 1000.0 / ((n - n_exc) * recall_duration_ms * dt_ms),
        "recruitment_fraction": float(fired_any.mean()),
        "rate_cv_squared_10ms": _population_rate_cv_squared(bin_counts),
        "finite_failures": finite_failures,
        "max_abs_voltage": max_abs_voltage,
        "neuron_steps": n * recall_duration_ms,
    }


def simulate_recurrent_association(
    *,
    population_size: int,
    seed: int,
    rule: str,
    out_degree: int = 32,
    event_group_fraction_of_excitatory: float = 0.05,
    training_repetitions: int = 50,
    interference_repetitions: int = 20,
    training_lags_ms: tuple[float, ...] = (5.0, 15.0, 25.0),
    learning_rate: float = 0.01,
    tau_ms: float = 20.0,
    initial_weight: float = 0.35,
    weight_min: float = 0.05,
    weight_max: float = 0.70,
    excitatory_weight: float = 0.35,
    inhibitory_weight: float = 1.4,
    inhibitory_gain: float = 1.0,
    coupling_scale: float = 1.0,
    input_current: float = 6.0,
    cue_duration_ms: int = 10,
    recall_duration_ms: int = 80,
    readout_start_ms: int = 10,
    dt_ms: float = 1.0,
) -> dict[str, Any]:
    """Train and evaluate a randomized four-event directed cycle on a recurrent LIF graph."""
    if population_size < 100 or population_size % 5:
        raise ValueError("population_size must be >=100 and divisible by 5")
    if rule not in PLASTICITY_RULES:
        raise ValueError(f"rule must be selected from {PLASTICITY_RULES}")
    if out_degree < 1 or out_degree >= population_size:
        raise ValueError("out_degree must be in [1, population_size)")
    if not 0 < event_group_fraction_of_excitatory <= 0.1:
        raise ValueError("event_group_fraction_of_excitatory must be in (0, 0.1]")
    if training_repetitions < 1 or interference_repetitions < 1 or not training_lags_ms:
        raise ValueError("repetitions and training_lags_ms must be non-empty and positive")
    if min(learning_rate, tau_ms, dt_ms, cue_duration_ms, recall_duration_ms) <= 0:
        raise ValueError("learning and simulation scales must be positive")
    if readout_start_ms < 0 or readout_start_ms >= recall_duration_ms or weight_min >= weight_max:
        raise ValueError("readout_start_ms or weight bounds are invalid")
    if not weight_min <= initial_weight <= weight_max:
        raise ValueError("initial_weight must be within the configured weight bounds")
    if any(not np.isfinite(x) for x in (*training_lags_ms, learning_rate, tau_ms, initial_weight, weight_min, weight_max)):
        raise ValueError("learning and weight parameters must be finite")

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
    event_edge_mask = np.isin(graph[event_sources], event_targets)
    event_rows = np.broadcast_to(event_sources[:, None], graph[event_sources].shape)[event_edge_mask]
    event_cols = np.broadcast_to(np.arange(out_degree), graph[event_sources].shape)[event_edge_mask]
    weights[event_rows, event_cols] = initial_weight

    training_updates = _train_cycle(
        graph=graph, weights=weights, groups=groups, cycle=cycle, rule=rule,
        repetitions=training_repetitions, lags_ms=training_lags_ms,
        learning_rate=learning_rate, tau_ms=tau_ms, weight_min=weight_min, weight_max=weight_max,
    )
    original_successor = {int(cycle[i]): int(cycle[(i + 1) % 4]) for i in range(4)}
    reverse_successor = {int(reverse_cycle[i]): int(reverse_cycle[(i + 1) % 4]) for i in range(4)}
    training_counts = np.zeros((4, 4), dtype=np.int64)
    for source_id, target_id in original_successor.items():
        training_counts[source_id, target_id] = training_repetitions
    table_predictions = np.argmax(training_counts, axis=1)

    recall_args = {
        "graph": graph, "weights": weights, "groups": groups,
        "population_size": population_size, "input_current": input_current,
        "cue_duration_ms": cue_duration_ms, "recall_duration_ms": recall_duration_ms,
        "readout_start_ms": readout_start_ms, "excitatory_weight": excitatory_weight,
        "inhibitory_weight": inhibitory_weight, "inhibitory_gain": inhibitory_gain,
        "coupling_scale": coupling_scale, "dt_ms": dt_ms,
    }

    def evaluate(mapping: dict[int, int]) -> tuple[list[dict[str, Any]], float]:
        outputs = []
        correct = 0
        for cue_id in range(4):
            response = _recall_once(**recall_args, cue_id=cue_id)
            outputs.append(response)
            correct += int(response["predicted_group"] == mapping[cue_id])
        return outputs, correct / 4.0

    pre_outputs, pre_accuracy = evaluate(original_successor)
    trained_weights = weights.copy()
    interference_updates = _train_cycle(
        graph=graph, weights=weights, groups=groups, cycle=reverse_cycle, rule=rule,
        repetitions=interference_repetitions, lags_ms=training_lags_ms,
        learning_rate=learning_rate, tau_ms=tau_ms, weight_min=weight_min, weight_max=weight_max,
    )
    post_original_outputs, post_original_accuracy = evaluate(original_successor)
    post_reverse_outputs, post_reverse_accuracy = evaluate(reverse_successor)

    selected = event_edge_mask
    plastic_weights = weights[event_rows, event_cols]
    final_weights = weights[event_sources[:, None], np.broadcast_to(np.arange(out_degree), graph[event_sources].shape)]
    finite_failures = int(np.count_nonzero(~np.isfinite(weights)))
    all_outputs = pre_outputs + post_original_outputs + post_reverse_outputs
    total_neuron_steps = sum(int(x["neuron_steps"]) for x in all_outputs)
    elapsed = max(time.perf_counter() - started, 1e-12)
    mean_exc_rate = float(np.mean([x["excitatory_rate_hz"] for x in all_outputs]))
    mean_inh_rate = float(np.mean([x["inhibitory_rate_hz"] for x in all_outputs]))
    mean_recruitment = float(np.mean([x["recruitment_fraction"] for x in all_outputs]))
    mean_rate_cv2 = float(np.mean([x["rate_cv_squared_10ms"] for x in all_outputs]))
    mean_original_margin = float(np.mean([
        float(np.max(x["candidate_rates_hz"])) - float(np.partition(x["candidate_rates_hz"], -2)[-2])
        for x in pre_outputs
    ]))
    table_accuracy = float(np.mean([table_predictions[i] == original_successor[i] for i in range(4)]))
    return {
        "rule": rule,
        "population_size": population_size,
        "edge_count": int(graph.size),
        "event_group_size": event_count,
        "cycle": [int(x) for x in cycle],
        "reverse_cycle": [int(x) for x in reverse_cycle],
        "training_successor_accuracy": pre_accuracy,
        "post_interference_original_accuracy": post_original_accuracy,
        "post_interference_reverse_accuracy": post_reverse_accuracy,
        "retention_ratio_after_interference": post_original_accuracy / max(pre_accuracy, 0.25),
        "transition_frequency_accuracy": table_accuracy,
        "mean_original_response_margin_hz": mean_original_margin,
        "plastic_weight_lower_bound_fraction": float(np.mean(plastic_weights <= weight_min + 1e-7)) if plastic_weights.size else 0.0,
        "plastic_weight_upper_bound_fraction": float(np.mean(plastic_weights >= weight_max - 1e-7)) if plastic_weights.size else 0.0,
        "plastic_weight_mean_abs_change": float(np.mean(np.abs(final_weights - trained_weights[event_sources[:, None], np.broadcast_to(np.arange(out_degree), graph[event_sources].shape)]))),
        "training_edge_updates": training_updates,
        "interference_edge_updates": interference_updates,
        "mean_excitatory_rate_hz": mean_exc_rate,
        "mean_inhibitory_rate_hz": mean_inh_rate,
        "mean_recruitment_fraction": mean_recruitment,
        "mean_rate_cv_squared_10ms": mean_rate_cv2,
        "max_abs_voltage": max(float(x["max_abs_voltage"]) for x in all_outputs),
        "finite_failures": finite_failures + sum(int(x["finite_failures"]) for x in all_outputs),
        "elapsed_seconds": elapsed,
        "neuron_steps": total_neuron_steps,
        "neuron_steps_per_second": total_neuron_steps / elapsed,
    }
