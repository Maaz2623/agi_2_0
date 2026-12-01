"""Runner for E0007's slow postsynaptic scaling comparison."""

from __future__ import annotations

from typing import Any, Callable

from .reward_eligibility import simulate_delayed_reward_condition


def run_homeostatic_scaling(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    sizes = [int(value) for value in parameters.get("population_sizes", [10_000, 50_000, 100_000])]
    seeds = [int(value) for value in parameters.get("seeds", [1201, 1301, 1409, 1511, 1601])]
    rules = tuple(parameters.get("rules", ["eligibility", "eligibility_with_scaling"]))
    delays = [float(value) for value in parameters.get("reward_delays_ms", [0, 250, 1000])]
    supported = {"eligibility", "eligibility_with_scaling"}
    if not sizes or any(size < 100 or size % 5 for size in sizes):
        raise ValueError("population_sizes must be non-empty, >=100, and divisible by five")
    if not seeds or not rules or not set(rules).issubset(supported):
        raise ValueError("seeds and supported rules must be non-empty")
    if not delays or any(delay < 0 for delay in delays):
        raise ValueError("reward_delays_ms must be non-empty and non-negative")

    scaling_tau = float(parameters.get("scaling_time_constant_episodes", 20))
    scalar = {
        "out_degree": int(parameters.get("out_degree", 32)),
        "event_group_fraction_of_excitatory": float(parameters.get("event_group_fraction_of_excitatory", 0.05)),
        "training_repetitions": int(parameters.get("training_repetitions", 100)),
        "training_lags_ms": tuple(float(x) for x in parameters.get("training_lags_ms", [5, 15, 25])),
        "pair_learning_rate": float(parameters.get("pair_learning_rate", 0.01)),
        "pair_tau_ms": float(parameters.get("pair_tau_ms", 20)),
        "eligibility_tau_ms": float(parameters.get("eligibility_tau_ms", 1000)),
        "reward_learning_rate": float(parameters.get("reward_learning_rate", 1)),
        "initial_weight": float(parameters.get("initial_weight", 0.35)),
        "weight_min": float(parameters.get("weight_min", 0.05)),
        "weight_max": float(parameters.get("weight_max", 0.70)),
        "excitatory_weight": float(parameters.get("excitatory_weight", 0.35)),
        "inhibitory_weight": float(parameters.get("inhibitory_weight", 1.4)),
        "inhibitory_gain": float(parameters.get("inhibitory_gain", 1)),
        "coupling_scale": float(parameters.get("coupling_scale", 1)),
        "input_current": float(parameters.get("input_current", 6)),
        "cue_duration_ms": int(parameters.get("cue_duration_ms", 40)),
        "recall_duration_ms": int(parameters.get("recall_duration_ms", 100)),
        "readout_start_ms": int(parameters.get("readout_start_ms", 40)),
        "dt_ms": float(parameters.get("dt_ms", 1)),
    }
    completed = failures = total_steps = total_edges = 0
    for size in sizes:
        for run_seed in seeds:
            for rule in rules:
                for delay in delays:
                    result = simulate_delayed_reward_condition(
                        population_size=size,
                        seed=run_seed,
                        rule="reward_mod_eligibility",
                        reward_delay_ms=delay,
                        scaling_time_constant_episodes=(scaling_tau if rule == "eligibility_with_scaling" else None),
                        **scalar,
                    )
                    dimensions = {
                        "population_size": size,
                        "seed": run_seed,
                        "rule": rule,
                        "reward_delay_ms": delay,
                    }
                    for name, value in result.items():
                        if isinstance(value, (int, float)) and name not in {"population_size", "edge_count", "reward_delay_ms"}:
                            emit_metric(name, value, step=completed, **dimensions)
                    emit_metric("cycle", result["cycle"], step=completed, **dimensions)
                    completed += 1
                    failures += int(result["finite_failures"] > 0)
                    total_steps += result["neuron_steps"]
                    total_edges += result["edge_count"]
    expected = len(sizes) * len(seeds) * len(rules) * len(delays)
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
        "scaling_time_constant_episodes": scaling_tau,
        "total_neuron_steps": total_steps,
        "mean_edges_per_condition": total_edges / max(completed, 1),
        "out_degree": scalar["out_degree"],
        "training_repetitions_per_transition": scalar["training_repetitions"],
        "chance_accuracy": 0.25,
        "interpretation_limit": "synthetic task-specific synaptic normalization under scripted training event timing; not measured rate homeostasis or language generalization",
    }
