"""Seed-generated symbol association learned from simulated network spikes."""

from __future__ import annotations

import time
from typing import Any, Callable

import numpy as np

from .network import make_random_outgoing_graph, _population_rate_cv_squared

ONLINE_RULES = (
    "no_learning",
    "symmetric_hebb",
    "online_pair_stdp",
    "online_stdp_scaling",
    "online_stdp_adaptive_threshold",
    "online_reward_eligibility",
)


def generate_transition_source(seed: int, vocabulary_size: int) -> tuple[np.ndarray, np.ndarray]:
    """Create a new random stochastic relation for this run; never pass it to the network."""
    if vocabulary_size < 3:
        raise ValueError("vocabulary_size must be at least three")
    rng = np.random.default_rng(seed)
    matrix = np.zeros((vocabulary_size, vocabulary_size), dtype=np.float64)
    dominant = np.empty(vocabulary_size, dtype=np.int64)
    for source in range(vocabulary_size):
        candidates = np.delete(np.arange(vocabulary_size), source)
        dominant[source] = int(rng.choice(candidates))
        matrix[source, candidates] = 0.20 / (vocabulary_size - 2)
        matrix[source, dominant[source]] = 0.80
    return matrix, dominant


def sample_transition_examples(
    matrix: np.ndarray, count: int, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    if count < 1 or matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError("count must be positive and matrix must be square")
    rng = np.random.default_rng(seed)
    source = rng.integers(0, matrix.shape[0], size=count, dtype=np.int64)
    target = np.array([rng.choice(matrix.shape[1], p=matrix[s]) for s in source], dtype=np.int64)
    return source, target


def _choose_response(activity_by_group: np.ndarray, cue: int, rng: np.random.Generator) -> tuple[int, float]:
    candidates = np.flatnonzero(np.arange(activity_by_group.size) != cue)
    values = activity_by_group[candidates]
    order = np.sort(values)
    margin = float(order[-1] - order[-2]) if order.size > 1 else 0.0
    winners = candidates[values == values.max()]
    return int(rng.choice(winners)), margin


def _spike_pair_update(
    weights: np.ndarray,
    eligibility: np.ndarray | None,
    plastic_rows: np.ndarray,
    plastic_slots: np.ndarray,
    plastic_targets: np.ndarray,
    outgoing_edge_map: np.ndarray,
    incoming_edge_map: np.ndarray,
    incoming_counts: np.ndarray,
    last_pre: np.ndarray,
    last_post: np.ndarray,
    fired_event: np.ndarray,
    step: int,
    rule: str,
    learning_rate: float,
    tau_ms: float,
    eligibility_tau_ms: float,
    edge_trace_time: np.ndarray | None,
    weight_min: float,
    weight_max: float,
) -> int:
    """Update only contacts whose pre/post spikes actually occurred in simulation."""
    updates = 0
    pre_spikes = fired_event
    if pre_spikes.size:
        edge_ids = outgoing_edge_map[pre_spikes].reshape(-1)
        edge_ids = edge_ids[edge_ids >= 0]
        if edge_ids.size:
            ages = step - last_post[plastic_targets[edge_ids]]
            valid = (ages > 0) & (ages <= tau_ms * 8)
            chosen = edge_ids[valid]
            if chosen.size:
                magnitude = learning_rate * np.exp(-ages[valid] / tau_ms)
                if rule == "online_pair_stdp":
                    rows, slots = plastic_rows[chosen], plastic_slots[chosen]
                    weights[rows, slots] -= magnitude
                    weights[rows, slots] = np.clip(weights[rows, slots], weight_min, weight_max)
                elif rule in {"online_stdp_scaling", "online_stdp_adaptive_threshold"}:
                    rows, slots = plastic_rows[chosen], plastic_slots[chosen]
                    weights[rows, slots] -= magnitude
                    weights[rows, slots] = np.clip(weights[rows, slots], weight_min, weight_max)
                elif rule == "symmetric_hebb":
                    rows, slots = plastic_rows[chosen], plastic_slots[chosen]
                    weights[rows, slots] += magnitude
                    weights[rows, slots] = np.clip(weights[rows, slots], weight_min, weight_max)
                elif rule == "online_reward_eligibility":
                    previous = edge_trace_time[chosen]
                    eligibility[chosen] *= np.exp(-np.maximum(step - previous, 0) / eligibility_tau_ms)
                    eligibility[chosen] -= magnitude
                    edge_trace_time[chosen] = step
                updates += int(chosen.size)

    if pre_spikes.size:
        last_pre[pre_spikes] = step

    if pre_spikes.size:
        incoming = incoming_edge_map[pre_spikes]
        postsyn_edges = incoming.reshape(-1)
        postsyn_edges = postsyn_edges[postsyn_edges >= 0]
        if postsyn_edges.size:
            sources = plastic_rows[postsyn_edges]
            ages = step - last_pre[sources]
            valid = (ages > 0) & (ages <= tau_ms * 8)
            chosen = postsyn_edges[valid]
            if chosen.size:
                magnitude = learning_rate * np.exp(-ages[valid] / tau_ms)
                if rule in {"online_pair_stdp", "online_stdp_scaling", "online_stdp_adaptive_threshold"}:
                    rows, slots = plastic_rows[chosen], plastic_slots[chosen]
                    weights[rows, slots] += magnitude
                    np.clip(weights[rows, slots], weight_min, weight_max, out=weights[rows, slots])
                elif rule == "symmetric_hebb":
                    rows, slots = plastic_rows[chosen], plastic_slots[chosen]
                    weights[rows, slots] += magnitude
                    np.clip(weights[rows, slots], weight_min, weight_max, out=weights[rows, slots])
                elif rule == "online_reward_eligibility":
                    previous = edge_trace_time[chosen]
                    eligibility[chosen] *= np.exp(-np.maximum(step - previous, 0) / eligibility_tau_ms)
                    eligibility[chosen] += magnitude
                    edge_trace_time[chosen] = step
                updates += int(chosen.size)

    if pre_spikes.size:
        last_post[pre_spikes] = step
    return updates


def _scale_task_edges(
    weights: np.ndarray,
    rows: np.ndarray,
    slots: np.ndarray,
    targets: np.ndarray,
    target_sums: np.ndarray,
    population_size: int,
    tau_episodes: float,
    weight_min: float,
    weight_max: float,
) -> float:
    current = np.bincount(targets, weights=weights[rows, slots], minlength=population_size)
    desired = current + (1.0 - np.exp(-1.0 / tau_episodes)) * (target_sums - current)
    factors = np.ones(population_size, dtype=np.float64)
    nonzero = current > 0
    factors[nonzero] = desired[nonzero] / current[nonzero]
    weights[rows, slots] = np.clip(weights[rows, slots] * factors[targets], weight_min, weight_max)
    return float(np.mean(np.abs(desired - current)))


def simulate_online_spike_condition(
    *,
    population_size: int,
    seed: int,
    rule: str,
    reward_delay_ms: float,
    vocabulary_size: int,
    training_examples: tuple[np.ndarray, np.ndarray],
    test_examples: tuple[np.ndarray, np.ndarray],
    out_degree: int = 32,
    event_group_fraction_of_excitatory: float = 0.04,
    token_duration_ms: int = 6,
    readout_duration_ms: int = 8,
    input_current: float = 6.0,
    pair_learning_rate: float = 0.001,
    pair_tau_ms: float = 20.0,
    eligibility_tau_ms: float = 1000.0,
    reward_learning_rate: float = 0.1,
    initial_weight: float = 0.35,
    weight_min: float = 0.05,
    weight_max: float = 0.70,
    scaling_time_constant_episodes: float = 20.0,
    threshold_target_rate_hz: float = 5.0,
    threshold_adaptation_rate: float = 0.0005,
    threshold_min: float = 0.8,
    threshold_max: float = 2.0,
    excitatory_weight: float = 0.35,
    inhibitory_weight: float = 1.4,
    inhibitory_gain: float = 1.0,
    coupling_scale: float = 1.0,
    dt_ms: float = 1.0,
) -> dict[str, Any]:
    if population_size < 100 or population_size % 5:
        raise ValueError("population_size must be >=100 and divisible by five")
    if rule not in ONLINE_RULES:
        raise ValueError(f"rule must be selected from {ONLINE_RULES}")
    if vocabulary_size < 3:
        raise ValueError("vocabulary_size must be at least three")
    if reward_delay_ms < 0 or token_duration_ms < 2 or readout_duration_ms < 1 or out_degree < 1 or out_degree >= population_size:
        raise ValueError("reward delay, token duration, or out degree is invalid")
    if rule != "online_reward_eligibility" and reward_delay_ms != 0:
        raise ValueError("reward delays are only crossed for online_reward_eligibility")

    start_time = time.perf_counter()
    rng = np.random.default_rng(seed + 513)
    graph = make_random_outgoing_graph(population_size, out_degree, seed)
    n_exc = population_size * 4 // 5
    group_size = max(1, round(n_exc * event_group_fraction_of_excitatory))
    cells = rng.permutation(n_exc)
    groups = [cells[i * group_size:(i + 1) * group_size] for i in range(vocabulary_size)]
    event_cells = np.concatenate(groups)
    weight = np.full(graph.shape, excitatory_weight, dtype=np.float32)
    targets_from_events = graph[event_cells]
    mask = np.isin(targets_from_events, event_cells)
    plastic_rows = np.broadcast_to(event_cells[:, None], targets_from_events.shape)[mask]
    plastic_slots = np.broadcast_to(np.arange(out_degree), targets_from_events.shape)[mask]
    plastic_targets = graph[plastic_rows, plastic_slots]
    weight[plastic_rows, plastic_slots] = initial_weight

    outgoing_edge_map = np.full(graph.shape, -1, dtype=np.int32)
    outgoing_edge_map[plastic_rows, plastic_slots] = np.arange(plastic_rows.size, dtype=np.int32)
    counts = np.bincount(plastic_targets, minlength=population_size)
    max_incoming = max(int(counts.max(initial=0)), 1)
    incoming_edge_map = np.full((population_size, max_incoming), -1, dtype=np.int32)
    positions = np.zeros(population_size, dtype=np.int32)
    for edge_id, target in enumerate(plastic_targets):
        incoming_edge_map[target, positions[target]] = edge_id
        positions[target] += 1
    target_sums = counts.astype(np.float64) * initial_weight

    excitatory = np.arange(population_size) < n_exc
    event_mask = np.zeros(population_size, dtype=bool)
    event_mask[event_cells] = True
    cell_group = np.full(population_size, -1, dtype=np.int16)
    for group_id, group in enumerate(groups):
        cell_group[group] = group_id
    decay_m, decay_syn = np.exp(-dt_ms / 20.0), np.exp(-dt_ms / 5.0)
    refractory_steps = max(1, round(2.0 / dt_ms))
    threshold_tau_ms = 100.0
    threshold_decay = np.exp(-dt_ms / threshold_tau_ms)
    target_rate_trace = threshold_target_rate_hz * threshold_tau_ms / 1000.0
    threshold = np.ones(population_size, dtype=np.float64)
    rate_trace = np.zeros(population_size, dtype=np.float64)
    voltage = np.zeros(population_size, dtype=np.float64)
    current_e = np.zeros(population_size, dtype=np.float64)
    current_i = np.zeros(population_size, dtype=np.float64)
    refractory = np.zeros(population_size, dtype=np.int16)
    last_pre = np.full(population_size, -1_000_000, dtype=np.int64)
    last_post = np.full(population_size, -1_000_000, dtype=np.int64)
    eligibility = np.zeros(plastic_rows.size, dtype=np.float32) if rule == "online_reward_eligibility" else None
    edge_trace_time = np.zeros(plastic_rows.size, dtype=np.int64) if eligibility is not None else None
    weights_before = weight[plastic_rows, plastic_slots].copy()
    training_updates = reward_events = finite_failures = total_spikes = 0
    exc_spikes = inh_spikes = 0
    step_clock = 1
    rate_bins: list[int] = []
    prediction_rng = np.random.default_rng(seed + 971)

    def reset_dynamics() -> None:
        voltage.fill(0.0)
        current_e.fill(0.0)
        current_i.fill(0.0)
        refractory.fill(0)

    def run_token(token: int | None, learn: bool, duration_ms: int | None = None) -> tuple[np.ndarray, np.ndarray]:
        nonlocal step_clock, training_updates, finite_failures, total_spikes, exc_spikes, inh_spikes
        nonlocal voltage, current_e, current_i, refractory, threshold, rate_trace
        group_counts = np.zeros(vocabulary_size, dtype=np.int64)
        group_voltage_sum = np.zeros(vocabulary_size, dtype=np.float64)
        window_steps = token_duration_ms if duration_ms is None else duration_ms
        for _ in range(window_steps):
            current_e *= decay_syn
            current_i *= decay_syn
            active = refractory == 0
            voltage[active] = decay_m * voltage[active] + (1.0 - decay_m) * (
                current_e[active] - current_i[active]
            )
            if token is not None:
                active_input = groups[token][active[groups[token]]]
                voltage[active_input] += (1.0 - decay_m) * input_current
            fired = active & (voltage >= threshold)
            indices = np.flatnonzero(fired)
            if indices.size:
                valid_group_spikes = indices[event_mask[indices]]
                if valid_group_spikes.size:
                    np.add.at(group_counts, cell_group[valid_group_spikes], 1)
                e_idx = indices[excitatory[indices]]
                i_idx = indices[~excitatory[indices]]
                if learn and rule in {"online_pair_stdp", "online_stdp_scaling", "online_stdp_adaptive_threshold", "online_reward_eligibility", "symmetric_hebb"}:
                    training_updates += _spike_pair_update(
                        weight, eligibility, plastic_rows, plastic_slots, plastic_targets,
                        outgoing_edge_map, incoming_edge_map, counts, last_pre, last_post,
                        indices[event_mask[indices]], step_clock, rule, pair_learning_rate,
                        pair_tau_ms, eligibility_tau_ms, edge_trace_time, weight_min, weight_max,
                    )
                if coupling_scale > 0:
                    if e_idx.size:
                        np.add.at(current_e, graph[e_idx].reshape(-1), weight[e_idx].reshape(-1) * coupling_scale)
                    if i_idx.size:
                        np.add.at(current_i, graph[i_idx].reshape(-1), inhibitory_weight * inhibitory_gain * coupling_scale)
                voltage[indices] = 0.0
                refractory[indices] = refractory_steps
                exc_spikes += int(e_idx.size)
                inh_spikes += int(i_idx.size)
                total_spikes += int(indices.size)
            rate_bins.append(int(indices.size))
            group_voltage_sum += np.bincount(
                cell_group[event_cells], weights=voltage[event_cells], minlength=vocabulary_size
            )
            refractory[refractory > 0] -= 1
            if rule == "online_stdp_adaptive_threshold" and learn:
                rate_trace *= threshold_decay
                if indices.size:
                    rate_trace[indices] += 1.0
                threshold += threshold_adaptation_rate * (rate_trace - target_rate_trace)
                np.clip(threshold, threshold_min, threshold_max, out=threshold)
            bad = ~np.isfinite(voltage)
            if bad.any():
                finite_failures += int(bad.sum())
                voltage[bad] = 0.0
            step_clock += 1
        return group_counts, group_voltage_sum / max(group_size * window_steps, 1)

    def apply_reward(reward: float) -> None:
        nonlocal reward_events, eligibility
        if eligibility is None:
            return
        eligibility *= np.exp(-np.maximum(step_clock - edge_trace_time, 0) / eligibility_tau_ms)
        eligibility *= float(np.exp(-reward_delay_ms / eligibility_tau_ms))
        weight[plastic_rows, plastic_slots] = np.clip(
            weight[plastic_rows, plastic_slots] + reward_learning_rate * reward * eligibility,
            weight_min,
            weight_max,
        )
        eligibility.fill(0.0)
        edge_trace_time.fill(step_clock)
        reward_events += 1

    train_source, train_target = training_examples
    online_correct = 0
    for episode, (source, target) in enumerate(zip(train_source, train_target)):
        reset_dynamics()
        # Examples are independent episodes; local timing traces do not cross boundaries.
        last_pre.fill(-1_000_000)
        last_post.fill(-1_000_000)
        run_token(int(source), learn=True)
        counts_by_group, voltage_by_group = run_token(None, learn=True, duration_ms=readout_duration_ms)
        response = counts_by_group / max(group_size, 1) + voltage_by_group
        prediction, _ = _choose_response(response, int(source), prediction_rng)
        online_correct += int(prediction == int(target))
        run_token(int(target), learn=True)
        if rule == "online_reward_eligibility":
            apply_reward(1.0 if prediction == int(target) else -1.0)
        if rule == "online_stdp_scaling" and (episode + 1) % 1 == 0:
            _scale_task_edges(weight, plastic_rows, plastic_slots, plastic_targets,
                              target_sums, population_size, scaling_time_constant_episodes,
                              weight_min, weight_max)

    test_source, test_target = test_examples
    test_correct = 0
    response_margins: list[float] = []
    table_counts = np.zeros((vocabulary_size, vocabulary_size), dtype=np.int64)
    np.add.at(table_counts, (train_source, train_target), 1)
    table_predictions = np.argmax(table_counts, axis=1)
    table_correct = 0
    for source, target in zip(train_source, train_target):
        table_correct += int(table_predictions[source] == target)
    for source, target in zip(test_source, test_target):
        reset_dynamics()
        run_token(int(source), learn=False)
        counts_by_group, voltage_by_group = run_token(None, learn=False, duration_ms=readout_duration_ms)
        response = counts_by_group / max(group_size, 1) + voltage_by_group
        prediction, margin = _choose_response(response, int(source), prediction_rng)
        response_margins.append(margin)
        test_correct += int(prediction == int(target))
        run_token(int(target), learn=False)

    if rule == "online_stdp_scaling":
        normalization_error = _scale_task_edges(
            weight, plastic_rows, plastic_slots, plastic_targets, target_sums,
            population_size, scaling_time_constant_episodes, weight_min, weight_max,
        )
    else:
        current_sums = np.bincount(plastic_targets, weights=weight[plastic_rows, plastic_slots], minlength=population_size)
        normalization_error = float(np.mean(np.abs(current_sums - target_sums)))
    elapsed = max(time.perf_counter() - start_time, 1e-12)
    plastic_weights = weight[plastic_rows, plastic_slots]
    bins = np.asarray(rate_bins, dtype=np.float64)
    threshold_summary = threshold[event_cells]
    return {
        "rule": rule,
        "population_size": population_size,
        "edge_count": int(graph.size),
        "event_group_size": group_size,
        "training_successor_accuracy": online_correct / max(len(train_source), 1),
        "heldout_sampled_successor_accuracy": test_correct / max(len(test_source), 1),
        "transition_frequency_sample_accuracy": table_correct / max(len(train_source), 1),
        "transition_frequency_heldout_accuracy": float(np.mean([
            table_predictions[s] == t for s, t in zip(test_source, test_target)
        ])),
        "reward_event_count": reward_events,
        "training_edge_updates": training_updates,
        "plastic_weight_lower_bound_fraction": float(np.mean(plastic_weights <= weight_min + 1e-7)) if plastic_weights.size else 0.0,
        "plastic_weight_upper_bound_fraction": float(np.mean(plastic_weights >= weight_max - 1e-7)) if plastic_weights.size else 0.0,
        "plastic_weight_mean_abs_change": float(np.mean(np.abs(plastic_weights - weights_before))) if plastic_weights.size else 0.0,
        "mean_abs_event_input_sum_error": normalization_error,
        "adaptive_threshold_mean": float(np.mean(threshold_summary)),
        "adaptive_threshold_std": float(np.std(threshold_summary)),
        "mean_excitatory_rate_hz": exc_spikes * 1000.0 / (n_exc * (len(train_source) + len(test_source)) * (2 * token_duration_ms + readout_duration_ms) * dt_ms),
        "mean_inhibitory_rate_hz": inh_spikes * 1000.0 / ((population_size - n_exc) * (len(train_source) + len(test_source)) * (2 * token_duration_ms + readout_duration_ms) * dt_ms),
        "mean_recruitment_fraction_per_window": float(np.mean(bins > 0)) if bins.size else 0.0,
        "population_rate_cv_squared_per_step": _population_rate_cv_squared(bins),
        "mean_test_response_margin_spikes": float(np.mean(response_margins)) if response_margins else 0.0,
        "finite_failures": finite_failures + int(np.count_nonzero(~np.isfinite(weight))),
        "elapsed_seconds": elapsed,
        "neuron_steps": int(population_size * (len(train_source) + len(test_source)) * (2 * token_duration_ms + readout_duration_ms)),
        "neuron_steps_per_second": population_size * (len(train_source) + len(test_source)) * (2 * token_duration_ms + readout_duration_ms) / elapsed,
    }


def run_online_spike_learning(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    sizes = [int(x) for x in parameters.get("population_sizes", [10_000, 50_000, 100_000])]
    seeds = [int(x) for x in parameters.get("seeds", [2101, 2203, 2309, 2411, 2503])]
    rules = tuple(parameters.get("rules", ONLINE_RULES))
    delays = [float(x) for x in parameters.get("reward_delays_ms", [0, 1000])]
    if not sizes or any(n < 100 or n % 5 for n in sizes):
        raise ValueError("population_sizes must contain sizes >=100 divisible by five")
    if not seeds or not rules or not set(rules).issubset(ONLINE_RULES):
        raise ValueError("seeds and supported rules must be non-empty")
    vocab = int(parameters.get("vocabulary_size", 8))
    train_count = int(parameters.get("training_examples", 128))
    test_count = int(parameters.get("test_examples", 128))
    scalar = {
        "out_degree": int(parameters.get("out_degree", 32)),
        "event_group_fraction_of_excitatory": float(parameters.get("event_group_fraction_of_excitatory", 0.04)),
        "token_duration_ms": int(parameters.get("token_duration_ms", 6)),
        "readout_duration_ms": int(parameters.get("readout_duration_ms", 8)),
        "input_current": float(parameters.get("input_current", 6)),
        "pair_learning_rate": float(parameters.get("pair_learning_rate", 0.001)),
        "pair_tau_ms": float(parameters.get("pair_tau_ms", 20)),
        "eligibility_tau_ms": float(parameters.get("eligibility_tau_ms", 1000)),
        "reward_learning_rate": float(parameters.get("reward_learning_rate", 0.1)),
        "initial_weight": float(parameters.get("initial_weight", 0.35)),
        "weight_min": float(parameters.get("weight_min", 0.05)),
        "weight_max": float(parameters.get("weight_max", 0.70)),
        "scaling_time_constant_episodes": float(parameters.get("scaling_time_constant_episodes", 20)),
        "threshold_target_rate_hz": float(parameters.get("threshold_target_rate_hz", 5)),
        "threshold_adaptation_rate": float(parameters.get("threshold_adaptation_rate", 0.0005)),
        "threshold_min": float(parameters.get("threshold_min", 0.8)),
        "threshold_max": float(parameters.get("threshold_max", 2.0)),
        "excitatory_weight": float(parameters.get("excitatory_weight", 0.35)),
        "inhibitory_weight": float(parameters.get("inhibitory_weight", 1.4)),
        "inhibitory_gain": float(parameters.get("inhibitory_gain", 1)),
        "coupling_scale": float(parameters.get("coupling_scale", 1)),
        "dt_ms": float(parameters.get("dt_ms", 1)),
    }
    completed = failures = total_steps = total_edges = 0
    for run_seed in seeds:
        matrix, _ = generate_transition_source(run_seed + 7001, vocab)
        train = sample_transition_examples(matrix, train_count, run_seed + 7011)
        test = sample_transition_examples(matrix, test_count, run_seed + 7021)
        for size in sizes:
            for rule in rules:
                rule_delays = delays if rule == "online_reward_eligibility" else [0.0]
                for delay in rule_delays:
                    result = simulate_online_spike_condition(
                        population_size=size,
                        seed=run_seed,
                        rule=rule,
                        reward_delay_ms=delay,
                        vocabulary_size=vocab,
                        training_examples=train,
                        test_examples=test,
                        **scalar,
                    )
                    dims = {"population_size": size, "seed": run_seed, "rule": rule, "reward_delay_ms": delay}
                    for name, value in result.items():
                        if isinstance(value, (int, float)) and name not in {"population_size", "edge_count"}:
                            emit_metric(name, value, step=completed, **dims)
                    completed += 1
                    failures += int(result["finite_failures"] > 0)
                    total_steps += result["neuron_steps"]
                    total_edges += result["edge_count"]
    expected = len(seeds) * len(sizes) * sum(2 if rule == "online_reward_eligibility" else 1 for rule in rules)
    if completed != expected:
        raise RuntimeError(f"condition count mismatch: expected {expected}, completed {completed}")
    return {
        "status": "completed_with_numeric_failures" if failures else "completed",
        "condition_count": completed,
        "condition_failures": failures,
        "population_sizes": sizes,
        "seeds": seeds,
        "rules": list(rules),
        "reward_delays_ms": delays,
        "total_neuron_steps": total_steps,
        "mean_edges_per_condition": total_edges / max(completed, 1),
        "vocabulary_size": vocab,
        "training_examples": train_count,
        "test_examples": test_count,
        "chance_accuracy": 1.0 / (vocab - 1),
        "interpretation_limit": "random seed-specific stochastic symbol associations; generated mapping is hidden from the network; not language generalization",
    }
