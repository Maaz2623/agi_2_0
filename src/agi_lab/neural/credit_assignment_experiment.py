"""Delayed contextual reward credit assignment in sparse spiking networks."""

from __future__ import annotations

import time
from typing import Any, Callable

import numpy as np

from .network import make_random_outgoing_graph, _population_rate_cv_squared

METHODS = (
    "no_learning",
    "local_raw_reward_eligibility",
    "local_context_rpe_eligibility",
    "local_reward_no_trace",
    "reinforce_context_rpe",
    "tabular_context_action_value",
)


def generate_reward_mapping(seed: int, context_count: int, action_count: int) -> np.ndarray:
    """Generate evaluator-only optimal actions; learners receive no mapping argument."""
    if context_count < 2 or action_count < 2:
        raise ValueError("context_count and action_count must both be at least two")
    return np.random.default_rng(seed).integers(action_count, size=context_count, dtype=np.int64)


def draw_binary_reward(
    context: int,
    action: int,
    optimal_actions: np.ndarray,
    rng: np.random.Generator,
    optimal_probability: float,
    nonoptimal_probability: float,
) -> float:
    """Environment-only reward draw; returns +1 or -1, never the correct action."""
    probability = optimal_probability if action == int(optimal_actions[context]) else nonoptimal_probability
    return 1.0 if rng.random() < probability else -1.0


def _softmax(values: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    shifted = (values - np.max(values)) / max(temperature, 1e-6)
    exp_values = np.exp(np.clip(shifted, -40.0, 40.0))
    return exp_values / max(float(exp_values.sum()), 1e-12)


def _update_trace(
    eligibility: np.ndarray,
    trace_time: np.ndarray,
    step: int,
    edge_ids: np.ndarray,
    signs: np.ndarray,
    tau_ms: float,
) -> int:
    if edge_ids.size == 0:
        return 0
    valid = edge_ids >= 0
    ids = edge_ids[valid]
    if ids.size == 0:
        return 0
    sign = signs[valid]
    previous = trace_time[ids]
    eligibility[ids] *= np.exp(-np.maximum(step - previous, 0) / tau_ms)
    eligibility[ids] += sign
    trace_time[ids] = step
    return int(ids.size)


def simulate_spiking_condition(
    *,
    population_size: int,
    seed: int,
    method: str,
    reward_delay_ms: float,
    training_contexts: np.ndarray,
    heldout_contexts: np.ndarray,
    reward_fn: Callable[[int, int], float],
    context_count: int,
    action_count: int,
    distractor_schedule: np.ndarray,
    out_degree: int = 32,
    context_action_fanout: int = 8,
    event_group_fraction_of_excitatory: float = 0.04,
    token_duration_ms: int = 12,
    action_window_ms: int = 12,
    input_current: float = 12.0,
    action_bias_current: float = 8.0,
    readout_temperature: float = 0.05,
    synaptic_readout_gain: float = 1.0,
    eligibility_tau_ms: float = 1000.0,
    critic_learning_rate: float = 0.05,
    local_learning_rate: float = 0.005,
    weight_min: float = 0.05,
    weight_max: float = 0.70,
    initial_weight: float = 0.35,
    excitatory_weight: float = 0.7,
    inhibitory_weight: float = 1.4,
    inhibitory_gain: float = 0.5,
    coupling_scale: float = 1.0,
    dt_ms: float = 1.0,
) -> dict[str, Any]:
    """Train one LIF policy using only sampled action outcomes, then freeze and probe it."""
    if population_size < 100 or population_size % 5:
        raise ValueError("population_size must be >=100 and divisible by five")
    if method not in METHODS[:4]:
        raise ValueError("spiking method must be one of the four neural methods")
    if reward_delay_ms < 0 or out_degree < 1 or out_degree >= population_size:
        raise ValueError("reward delay or out_degree is invalid")
    if len(distractor_schedule) != len(training_contexts):
        raise ValueError("one distractor schedule is required per training choice")

    started = time.perf_counter()
    rng = np.random.default_rng(seed + 1201)
    action_rng = np.random.default_rng(seed + 2203)
    graph = make_random_outgoing_graph(population_size, out_degree, seed)
    n_exc = population_size * 4 // 5
    group_size = max(1, round(n_exc * event_group_fraction_of_excitatory))
    actual_context_action_fanout = min(context_action_fanout, group_size)
    if context_action_fanout < 1 or actual_context_action_fanout * action_count > out_degree:
        raise ValueError("context_action_fanout must fit one balanced projection per action population")
    group_count = context_count + action_count
    selected_cells = rng.permutation(n_exc)[:group_count * group_size]
    groups = [selected_cells[i * group_size:(i + 1) * group_size] for i in range(group_count)]
    context_groups = groups[:context_count]
    action_groups = groups[context_count:]
    context_cells = np.concatenate(context_groups)
    action_cells = np.concatenate(action_groups)
    event_cells = np.concatenate((context_cells, action_cells))
    cell_group = np.full(population_size, -1, dtype=np.int16)
    context_mask = np.zeros(population_size, dtype=bool)
    action_mask = np.zeros(population_size, dtype=bool)
    for group_id, group in enumerate(context_groups):
        cell_group[group] = group_id
        context_mask[group] = True
    for action_id, group in enumerate(action_groups):
        cell_group[group] = context_count + action_id
        action_mask[group] = True

    # Context populations are input channels. Give each one an equal, seeded-random
    # projection to every action population so learning can affect the choice readout
    # without encoding any context-to-correct-action mapping.
    for source in context_cells:
        slot = 0
        for group in action_groups:
            graph[source, slot:slot + actual_context_action_fanout] = rng.choice(
                group, size=actual_context_action_fanout, replace=False
            )
            slot += actual_context_action_fanout

    weight = np.full(graph.shape, excitatory_weight, dtype=np.float32)
    targets_from_context = graph[context_cells]
    action_target_mask = action_mask[targets_from_context]
    plastic_rows = np.broadcast_to(context_cells[:, None], targets_from_context.shape)[action_target_mask]
    plastic_slots = np.broadcast_to(np.arange(out_degree), targets_from_context.shape)[action_target_mask]
    plastic_targets = graph[plastic_rows, plastic_slots]
    weight[plastic_rows, plastic_slots] = initial_weight
    edge_count = int(plastic_rows.size)

    outgoing_edge_map = np.full(graph.shape, -1, dtype=np.int32)
    outgoing_edge_map[plastic_rows, plastic_slots] = np.arange(edge_count, dtype=np.int32)
    incoming_counts = np.bincount(plastic_targets, minlength=population_size)
    max_incoming = max(int(incoming_counts.max(initial=0)), 1)
    incoming_edge_map = np.full((population_size, max_incoming), -1, dtype=np.int32)
    incoming_positions = np.zeros(population_size, dtype=np.int32)
    for edge_id, target in enumerate(plastic_targets):
        incoming_edge_map[target, incoming_positions[target]] = edge_id
        incoming_positions[target] += 1

    excitatory = np.arange(population_size) < n_exc
    decay_m = np.exp(-dt_ms / 20.0)
    decay_syn = np.exp(-dt_ms / 5.0)
    refractory_steps = max(1, round(2.0 / dt_ms))
    voltage = np.zeros(population_size, dtype=np.float64)
    current_e = np.zeros(population_size, dtype=np.float64)
    current_i = np.zeros(population_size, dtype=np.float64)
    refractory = np.zeros(population_size, dtype=np.int16)
    last_pre = np.full(population_size, -1_000_000, dtype=np.int64)
    last_post = np.full(population_size, -1_000_000, dtype=np.int64)
    eligibility = np.zeros(edge_count, dtype=np.float32)
    trace_time = np.zeros(edge_count, dtype=np.int64)
    baseline = np.zeros(context_count, dtype=np.float64)
    policy_logits = np.zeros((context_count, action_count), dtype=np.float64)
    tabular_values = np.zeros((context_count, action_count), dtype=np.float64)
    weight_initial = weight[plastic_rows, plastic_slots].copy()
    plastic_source_group = cell_group[plastic_rows]
    plastic_action_group = cell_group[plastic_targets] - context_count
    finite_failures = spike_count = eligibility_updates = reward_updates = neuron_steps = 0
    excitatory_spikes = inhibitory_spikes = 0
    step_clock = 1
    simulated_duration_ms = 0.0
    training_rewards: list[float] = []
    reward_signals: list[float] = []
    eligibility_magnitudes: list[float] = []
    bin_counts: list[int] = []

    def reset_episode_dynamics() -> None:
        voltage.fill(0.0)
        current_e.fill(0.0)
        current_i.fill(0.0)
        refractory.fill(0)
        last_pre.fill(-1_000_000)
        last_post.fill(-1_000_000)

    def advance_quiet(milliseconds: float) -> None:
        """Advance elapsed time analytically between sparse distractor events."""
        nonlocal step_clock, simulated_duration_ms, voltage, current_e, current_i
        steps = max(0, int(round(milliseconds / dt_ms)))
        if steps == 0:
            return
        voltage *= decay_m ** steps
        current_e *= decay_syn ** steps
        current_i *= decay_syn ** steps
        refractory[:] = np.maximum(refractory.astype(np.int64) - steps, 0).astype(np.int16)
        step_clock += steps
        simulated_duration_ms += steps * dt_ms

    def step_network(token_context: int | None, duration: int, learn_trace: bool) -> np.ndarray:
        nonlocal finite_failures, spike_count, excitatory_spikes, inhibitory_spikes
        nonlocal eligibility_updates, neuron_steps, step_clock, simulated_duration_ms, current_e, current_i
        group_counts = np.zeros(action_count, dtype=np.int64)
        for _ in range(duration):
            current_e *= decay_syn
            current_i *= decay_syn
            active = refractory == 0
            voltage[active] = decay_m * voltage[active] + (1.0 - decay_m) * (
                current_e[active] - current_i[active]
            )
            if token_context is not None:
                input_group = context_groups[token_context]
                active_input = input_group[active[input_group]]
                voltage[active_input] += (1.0 - decay_m) * input_current
            else:
                active_actions = action_cells[active[action_cells]]
                voltage[active_actions] += (1.0 - decay_m) * action_bias_current
            fired = active & (voltage >= 1.0)
            indices = np.flatnonzero(fired)
            if indices.size:
                action_fired = indices[action_mask[indices]]
                context_fired = indices[context_mask[indices]]
                if action_fired.size:
                    group_ids = cell_group[action_fired] - context_count
                    np.add.at(group_counts, group_ids, 1)
                if learn_trace and method in {"local_raw_reward_eligibility", "local_context_rpe_eligibility"}:
                    if context_fired.size:
                        edge_ids = outgoing_edge_map[context_fired].reshape(-1)
                        edge_ids = edge_ids[edge_ids >= 0]
                        if edge_ids.size:
                            ages = step_clock - last_post[plastic_targets[edge_ids]]
                            valid = (ages > 0) & (ages <= 8.0 * eligibility_tau_ms)
                            ids = edge_ids[valid]
                            if ids.size:
                                signs = -np.exp(-ages[valid] / 20.0)
                                eligibility_updates += _update_trace(
                                    eligibility, trace_time, step_clock, ids, signs, eligibility_tau_ms
                                )
                    if action_fired.size:
                        edge_ids = incoming_edge_map[action_fired].reshape(-1)
                        edge_ids = edge_ids[edge_ids >= 0]
                        if edge_ids.size:
                            sources = plastic_rows[edge_ids]
                            ages = step_clock - last_pre[sources]
                            valid = (ages > 0) & (ages <= 160.0)
                            ids = edge_ids[valid]
                            if ids.size:
                                signs = np.exp(-ages[valid] / 20.0)
                                eligibility_updates += _update_trace(
                                    eligibility, trace_time, step_clock, ids, signs, eligibility_tau_ms
                                )
                if context_fired.size and action_fired.size:
                    # Coincident pre/post spikes produce a local positive association trace.
                    edge_ids = outgoing_edge_map[context_fired].reshape(-1)
                    edge_ids = edge_ids[edge_ids >= 0]
                    if edge_ids.size:
                        coincident = np.isin(plastic_targets[edge_ids], action_fired)
                        ids = edge_ids[coincident]
                        if ids.size:
                            signs = np.ones(ids.size, dtype=np.float64)
                            eligibility_updates += _update_trace(
                                eligibility, trace_time, step_clock, ids, signs, eligibility_tau_ms
                            )
                if context_fired.size:
                    last_pre[context_fired] = step_clock
                if action_fired.size:
                    last_post[action_fired] = step_clock
                e_idx = indices[excitatory[indices]]
                i_idx = indices[~excitatory[indices]]
                if coupling_scale > 0:
                    if e_idx.size:
                        np.add.at(current_e, graph[e_idx].reshape(-1), weight[e_idx].reshape(-1) * coupling_scale)
                    if i_idx.size:
                        np.add.at(
                            current_i, graph[i_idx].reshape(-1), inhibitory_weight * inhibitory_gain * coupling_scale
                        )
                voltage[indices] = 0.0
                refractory[indices] = refractory_steps
                excitatory_spikes += int(e_idx.size)
                inhibitory_spikes += int(i_idx.size)
                spike_count += int(indices.size)
            bin_counts.append(int(indices.size))
            bad = ~np.isfinite(voltage)
            if bad.any():
                finite_failures += int(bad.sum())
                voltage[bad] = 0.0
            step_clock += 1
            neuron_steps += population_size
            simulated_duration_ms += dt_ms
        return group_counts

    def read_policy(context: int, action_counts: np.ndarray, stochastic: bool) -> tuple[int, np.ndarray]:
        response = np.zeros(action_count, dtype=np.float64)
        for action_id, group in enumerate(action_groups):
            response[action_id] = float(action_counts[action_id]) / group_size
            response[action_id] += float(np.sum(voltage[group])) / group_size
            pool = (plastic_source_group == context) & (plastic_action_group == action_id)
            if np.any(pool):
                response[action_id] += synaptic_readout_gain * float(np.mean(
                    weight[plastic_rows[pool], plastic_slots[pool]] - weight_initial[pool]
                ))
        probabilities = _softmax(response, temperature=readout_temperature)
        action = int(action_rng.choice(action_count, p=probabilities)) if stochastic else int(np.argmax(probabilities))
        return action, probabilities

    def apply_local_outcome(reward_signal: float, use_trace: bool) -> None:
        nonlocal eligibility, reward_updates
        reward_signals.append(float(reward_signal))
        if use_trace:
            eligibility *= np.exp(-np.maximum(step_clock - trace_time, 0) / eligibility_tau_ms)
            eligibility_magnitudes.append(float(np.mean(np.abs(eligibility))))
            weight[plastic_rows, plastic_slots] += local_learning_rate * reward_signal * eligibility
        else:
            now = step_clock
            post_age = now - last_post[plastic_targets]
            pre_age = now - last_pre[plastic_rows]
            delta = np.zeros(edge_count, dtype=np.float64)
            valid_ltd = (post_age > 0) & (post_age <= 160.0)
            valid_ltp = (pre_age > 0) & (pre_age <= 160.0)
            delta[valid_ltd] -= np.exp(-post_age[valid_ltd] / 20.0)
            delta[valid_ltp] += np.exp(-pre_age[valid_ltp] / 20.0)
            eligibility_magnitudes.append(float(np.mean(np.abs(delta))) if delta.size else 0.0)
            weight[plastic_rows, plastic_slots] += local_learning_rate * reward_signal * delta.astype(np.float32)
        weight[plastic_rows, plastic_slots] = np.clip(
            weight[plastic_rows, plastic_slots], weight_min, weight_max
        )
        if use_trace:
            eligibility.fill(0.0)
            trace_time.fill(step_clock)
        reward_updates += 1

    for episode, context_value in enumerate(training_contexts):
        context = int(context_value)
        reset_episode_dynamics()
        eligibility.fill(0.0)
        trace_time.fill(step_clock)
        step_network(context, token_duration_ms, learn_trace=True)
        action_counts = step_network(None, action_window_ms, learn_trace=True)
        action, probabilities = read_policy(context, action_counts, stochastic=True)
        if method != "local_reward_no_trace":
            target_action_mask = cell_group[plastic_targets] == context_count + action
            eligibility[~target_action_mask] = 0.0
        # The reward generator knows the hidden map. The learner sees only the returned scalar.
        reward = float(reward_fn(context, action))
        distractors = distractor_schedule[episode]
        if reward_delay_ms > 0 and len(distractors):
            gap = reward_delay_ms / (len(distractors) + 1)
            for distractor in distractors:
                advance_quiet(gap / 2.0)
                step_network(int(distractor), max(1, min(6, token_duration_ms)), learn_trace=True)
                step_network(None, max(1, min(6, action_window_ms)), learn_trace=True)
                advance_quiet(gap / 2.0)
        else:
            advance_quiet(reward_delay_ms)

        if method in {"local_raw_reward_eligibility", "local_context_rpe_eligibility"}:
            signal = reward
            if method == "local_context_rpe_eligibility":
                predicted_value = baseline[context]
                signal = reward - predicted_value
                baseline[context] += critic_learning_rate * signal
            apply_local_outcome(signal, use_trace=True)
        elif method == "local_reward_no_trace":
            apply_local_outcome(reward, use_trace=False)
        elif method == "reinforce_context_rpe":
            # Spiking policies do not use this method; it is a separate compact baseline.
            pass
        elif method == "tabular_context_action_value":
            pass
        training_rewards.append(reward)

    heldout_reward = heldout_trials = 0
    heldout_actions: list[int] = []
    heldout_action_probabilities: list[list[float]] = []
    for context_value in heldout_contexts:
        context = int(context_value)
        reset_episode_dynamics()
        step_network(context, token_duration_ms, learn_trace=False)
        action_counts = step_network(None, action_window_ms, learn_trace=False)
        action, probabilities = read_policy(context, action_counts, stochastic=True)
        outcome = float(reward_fn(context, action))
        heldout_actions.append(action)
        heldout_action_probabilities.append(probabilities.tolist())
        heldout_reward += outcome
        heldout_trials += 1

    plastic_weights = weight[plastic_rows, plastic_slots]
    bins = np.asarray(bin_counts, dtype=np.float64)
    elapsed = max(time.perf_counter() - started, 1e-12)
    training_window = float(np.mean(training_rewards[-64:])) if training_rewards else 0.0
    training_curve = {
        f"training_mean_reward_window_{index + 1}": float(np.mean(training_rewards[start:start + 64]))
        for index, start in enumerate(range(0, len(training_rewards), 64))
    }
    episodes_to_60 = next(
        (i + 1 for i in range(63, len(training_rewards)) if np.mean(training_rewards[i - 63:i + 1]) >= 0.5),
        0,
    )
    # Exclude analytically advanced idle/reward-delay time from firing-rate
    # denominators; retain the full elapsed experiment time separately.
    active_network_ms = max(neuron_steps * dt_ms / population_size, dt_ms)
    return {
        "method": method,
        "population_size": population_size,
        "plastic_edge_count": edge_count,
        "parameter_count": int(weight.size),
        "training_choices": int(len(training_contexts)),
        "training_mean_reward_last_64": training_window,
        **training_curve,
        "episodes_to_60pct_recent_reward": int(episodes_to_60),
        "heldout_actions": heldout_actions,
        "heldout_action_probabilities": heldout_action_probabilities,
        "heldout_mean_reward": heldout_reward / max(heldout_trials, 1),
        "eligibility_update_count": eligibility_updates,
        "reward_update_count": reward_updates,
        "eligibility_abs_mean_at_reward": float(np.mean(eligibility_magnitudes)) if eligibility_magnitudes else 0.0,
        "mean_abs_reward_learning_signal": float(np.mean(np.abs(reward_signals))) if reward_signals else 0.0,
        "plastic_weight_lower_bound_fraction": float(np.mean(plastic_weights <= weight_min + 1e-7)),
        "plastic_weight_upper_bound_fraction": float(np.mean(plastic_weights >= weight_max - 1e-7)),
        "plastic_weight_mean_abs_change": float(np.mean(np.abs(plastic_weights - weight_initial))),
        "mean_excitatory_rate_hz": excitatory_spikes * 1000.0 / (n_exc * active_network_ms),
        "mean_inhibitory_rate_hz": inhibitory_spikes * 1000.0 / ((population_size - n_exc) * active_network_ms),
        "mean_recruitment_fraction_per_window": float(np.mean(bins > 0)) if bins.size else 0.0,
        "population_rate_cv_squared_per_step": _population_rate_cv_squared(bins),
        "finite_failures": finite_failures + int(np.count_nonzero(~np.isfinite(weight))),
        "elapsed_seconds": elapsed,
        "neuron_steps": int(neuron_steps),
        "neuron_steps_per_second": neuron_steps / elapsed,
        "simulated_duration_ms": float(simulated_duration_ms),
        "active_network_duration_ms": float(active_network_ms),
        "total_spikes": int(spike_count),
    }


def simulate_policy_gradient_condition(
    *,
    method: str,
    seed: int,
    reward_delay_ms: float,
    training_contexts: np.ndarray,
    heldout_contexts: np.ndarray,
    reward_fn: Callable[[int, int], float],
    context_count: int,
    action_count: int,
    critic_learning_rate: float,
    training_choices: int,
) -> dict[str, Any]:
    started = time.perf_counter()
    rng = np.random.default_rng(seed + (3301 if method == "reinforce_context_rpe" else 4409))
    logits = np.zeros((context_count, action_count), dtype=np.float64)
    baseline = np.zeros(context_count, dtype=np.float64)
    values = np.zeros_like(logits)
    training_rewards: list[float] = []
    for context_value in training_contexts[:training_choices]:
        context = int(context_value)
        if method == "reinforce_context_rpe":
            probabilities = _softmax(logits[context])
            action = int(rng.choice(action_count, p=probabilities))
            reward = float(reward_fn(context, action))
            advantage = reward - baseline[context]
            gradient = -probabilities
            gradient[action] += 1.0
            eligibility_decay = float(np.exp(-reward_delay_ms / 1000.0))
            logits[context] += 0.05 * advantage * eligibility_decay * gradient
            baseline[context] += critic_learning_rate * advantage
        else:
            q = values[context]
            probabilities = _softmax(q, temperature=0.35)
            action = int(rng.choice(action_count, p=probabilities))
            reward = float(reward_fn(context, action))
            values[context, action] += 0.15 * (reward - values[context, action])
        training_rewards.append(reward)
    reward_sum = 0.0
    heldout_actions: list[int] = []
    for context_value in heldout_contexts:
        context = int(context_value)
        policy = logits[context] if method == "reinforce_context_rpe" else values[context]
        action = int(np.argmax(policy))
        heldout_actions.append(action)
        reward_sum += float(reward_fn(context, action))
    elapsed = time.perf_counter() - started
    return {
        "method": method,
        "population_size": 0,
        "parameter_count": int(logits.size if method == "reinforce_context_rpe" else values.size),
        "training_choices": int(training_choices),
        "training_mean_reward_last_64": float(np.mean(training_rewards[-64:])) if training_rewards else 0.0,
        **{
            f"training_mean_reward_window_{index + 1}": float(np.mean(training_rewards[start:start + 64]))
            for index, start in enumerate(range(0, len(training_rewards), 64))
        },
        "episodes_to_60pct_recent_reward": next(
            (i + 1 for i in range(63, len(training_rewards)) if np.mean(training_rewards[i - 63:i + 1]) >= 0.5),
            0,
        ),
        "heldout_actions": heldout_actions,
        "heldout_mean_reward": reward_sum / max(len(heldout_contexts), 1),
        "finite_failures": int(not np.isfinite(logits).all() or not np.isfinite(values).all()),
        "elapsed_seconds": elapsed,
        "neuron_steps": 0,
        "neuron_steps_per_second": 0.0,
        "reward_delay_ms": reward_delay_ms,
    }


def run_contextual_reward_credit_assignment(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    sizes = [int(value) for value in parameters.get("population_sizes", [10_000, 50_000, 100_000])]
    seeds = [int(value) for value in parameters.get("seeds", [4109, 4211, 4327, 4421, 4523])]
    methods = tuple(parameters.get("methods", METHODS))
    delays = [float(value) for value in parameters.get("reward_delays_ms", [0.0, 250.0, 1000.0])]
    context_count = int(parameters.get("context_count", 8))
    action_count = int(parameters.get("action_count", 4))
    training_choices = int(parameters.get("training_choices", 256))
    heldout_count = int(parameters.get("heldout_probes_per_context", 16)) * context_count
    scalar = {
        "event_group_fraction_of_excitatory": float(parameters.get("event_group_fraction_of_excitatory", 0.04)),
        "out_degree": int(parameters.get("out_degree", 32)),
        "context_action_fanout": int(parameters.get("context_action_fanout", 8)),
        "token_duration_ms": int(parameters.get("token_duration_ms", 12)),
        "action_window_ms": int(parameters.get("action_window_ms", 12)),
        "input_current": float(parameters.get("input_current", 12.0)),
        "action_bias_current": float(parameters.get("action_bias_current", 8.0)),
        "readout_temperature": float(parameters.get("readout_temperature", 0.05)),
        "synaptic_readout_gain": float(parameters.get("synaptic_readout_gain", 1.0)),
        "eligibility_tau_ms": float(parameters.get("eligibility_tau_ms", 1000.0)),
        "critic_learning_rate": float(parameters.get("critic_learning_rate", 0.05)),
        "local_learning_rate": float(parameters.get("local_learning_rate", 0.005)),
        "weight_min": float(parameters.get("weight_min", 0.05)),
        "weight_max": float(parameters.get("weight_max", 0.70)),
        "initial_weight": float(parameters.get("initial_weight", 0.35)),
        "excitatory_weight": float(parameters.get("excitatory_weight", 0.7)),
        "inhibitory_weight": float(parameters.get("inhibitory_weight", 1.4)),
        "inhibitory_gain": float(parameters.get("inhibitory_gain", 0.5)),
        "coupling_scale": float(parameters.get("coupling_scale", 1.0)),
        "dt_ms": float(parameters.get("dt_ms", 1.0)),
    }
    if not set(methods).issubset(METHODS) or not methods or not sizes or not seeds or not delays:
        raise ValueError("methods, population sizes, seeds, and delays must be non-empty and supported")
    expected = 0
    completed = failures = total_neuron_steps = 0
    for run_seed in seeds:
        optimal_actions = generate_reward_mapping(run_seed + 8001, context_count, action_count)
        task_rng = np.random.default_rng(run_seed + 9001)
        training_contexts = task_rng.integers(context_count, size=training_choices, dtype=np.int64)
        heldout_contexts = np.tile(np.arange(context_count, dtype=np.int64), heldout_count // context_count)
        heldout_contexts = np.random.default_rng(run_seed + 9101).permutation(heldout_contexts)
        distractor_schedule = np.random.default_rng(run_seed + 9201).integers(
            context_count, size=(training_choices, int(parameters.get("distractor_pulses", 4))), dtype=np.int64
        )
        for delay in delays:
            reward_rngs = {
                method: np.random.default_rng(run_seed + 10_000 + index * 101 + int(delay))
                for index, method in enumerate(methods)
            }
            reward_callbacks = {
                method: (
                    lambda context, action, rng=reward_rngs[method]: draw_binary_reward(
                        context, action, optimal_actions, rng,
                        float(parameters.get("optimal_reward_probability", 0.8)),
                        float(parameters.get("nonoptimal_reward_probability", 0.2)),
                    )
                )
                for method in methods
            }
            for method in methods:
                if method in METHODS[:4]:
                    for size in sizes:
                        result = simulate_spiking_condition(
                            population_size=size,
                            seed=run_seed,
                            method=method,
                            reward_delay_ms=delay,
                            training_contexts=training_contexts,
                            heldout_contexts=heldout_contexts,
                            reward_fn=reward_callbacks[method],
                            context_count=context_count,
                            action_count=action_count,
                            distractor_schedule=distractor_schedule,
                            **scalar,
                        )
                        actions = result.pop("heldout_actions")
                        result.pop("heldout_action_probabilities", None)
                        result["heldout_optimal_action_accuracy"] = float(np.mean([
                            action == int(optimal_actions[int(context)])
                            for action, context in zip(actions, heldout_contexts)
                        ]))
                        dimensions = {"population_size": size, "seed": run_seed, "method": method, "reward_delay_ms": delay}
                        for name, value in result.items():
                            if isinstance(value, (int, float)) and name not in {"population_size"}:
                                emit_metric(name, value, step=completed, **dimensions)
                        completed += 1
                        expected += 1
                        failures += int(result["finite_failures"] > 0)
                        total_neuron_steps += int(result["neuron_steps"])
                else:
                    result = simulate_policy_gradient_condition(
                        method=method,
                        seed=run_seed,
                        reward_delay_ms=delay,
                        training_contexts=training_contexts,
                        heldout_contexts=heldout_contexts,
                        reward_fn=reward_callbacks[method],
                        context_count=context_count,
                        action_count=action_count,
                        critic_learning_rate=scalar["critic_learning_rate"],
                        training_choices=training_choices,
                    )
                    actions = result.pop("heldout_actions")
                    result["heldout_optimal_action_accuracy"] = float(np.mean([
                        action == int(optimal_actions[int(context)])
                        for action, context in zip(actions, heldout_contexts)
                    ]))
                    dimensions = {"population_size": 0, "seed": run_seed, "method": method, "reward_delay_ms": delay}
                    for name, value in result.items():
                        if isinstance(value, (int, float)) and name not in {"population_size"}:
                            emit_metric(name, value, step=completed, **dimensions)
                    completed += 1
                    expected += 1
                    failures += int(result["finite_failures"] > 0)

    expected_from_config = (
        len(seeds) * len(delays) * (sum(method in METHODS[:4] for method in methods) * len(sizes)
                                    + sum(method in METHODS[4:] for method in methods))
    )
    if completed != expected_from_config or completed != expected:
        raise RuntimeError(f"condition count mismatch: expected {expected_from_config}, completed {completed}")
    return {
        "status": "completed_with_numeric_failures" if failures else "completed",
        "condition_count": completed,
        "condition_failures": failures,
        "population_sizes": sizes,
        "seeds": seeds,
        "methods": list(methods),
        "reward_delays_ms": delays,
        "total_neuron_steps": total_neuron_steps,
        "training_choices_per_seed_method": training_choices,
        "heldout_probes_per_context": heldout_count // context_count,
        "context_count": context_count,
        "action_count": action_count,
        "interpretation_limit": "synthetic stochastic contextual reward assignment; evaluator-only random optimal actions; not broad decision-making or language generalization",
    }
