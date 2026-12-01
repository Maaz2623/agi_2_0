"""Scale and robustness experiment for pair-based synaptic plasticity."""

from __future__ import annotations

from typing import Any, Callable

from .plasticity import RULE_NAMES, simulate_pair_plasticity


def run_pair_stdp_order_learning(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    counts = [int(value) for value in parameters.get("synapse_counts", [1000, 10_000, 100_000])]
    seeds = [int(value) for value in parameters.get("seeds", [11, 23, 47])]
    rules = tuple(parameters.get("rules", RULE_NAMES))
    jitters = tuple(float(value) for value in parameters.get("jitter_levels_ms", [0.0, 2.0, 5.0]))
    noises = tuple(float(value) for value in parameters.get("order_noise_levels", [0.0, 0.2, 0.4]))
    repetitions = int(parameters.get("repetitions", 200))
    learning_rate = float(parameters.get("learning_rate", 0.01))
    tau_ms = float(parameters.get("tau_ms", 20.0))
    if not counts or any(value < 2 for value in counts) or not seeds:
        raise ValueError("synapse_counts and seeds must be non-empty and valid")
    if not set(rules).issubset(RULE_NAMES) or not rules:
        raise ValueError(f"rules must be selected from {RULE_NAMES}")
    if not jitters or any(value < 0 for value in jitters):
        raise ValueError("jitter_levels_ms must be non-empty and non-negative")
    if not noises or any(not 0 <= value <= 1 for value in noises):
        raise ValueError("order_noise_levels must be non-empty and in [0, 1]")
    if repetitions < 1:
        raise ValueError("repetitions must be positive")

    completed = failures = 0
    total_presentations = 0
    for count in counts:
        for rule in rules:
            for run_seed in seeds:
                for jitter in jitters:
                    for noise in noises:
                        result = simulate_pair_plasticity(
                            synapse_count=count,
                            seed=run_seed,
                            rule=rule,
                            jitter_ms=jitter,
                            order_noise=noise,
                            repetitions=repetitions,
                            learning_rate=learning_rate,
                            tau_ms=tau_ms,
                        )
                        dimensions = {
                            "synapse_count": count,
                            "rule": rule,
                            "seed": run_seed,
                            "jitter_ms": jitter,
                            "order_noise": noise,
                        }
                        for name in (
                            "weight_auc", "mean_weight_pre_before_post", "mean_weight_post_before_pre",
                            "weight_separation", "heldout_order_specific_delta",
                            "weight_at_lower_bound_fraction", "weight_at_upper_bound_fraction",
                            "finite_failures", "elapsed_seconds", "synapse_presentations_per_second",
                        ):
                            emit_metric(name, result[name], step=completed, **dimensions)
                        completed += 1
                        failures += int(result["finite_failures"] > 0)
                        total_presentations += count * repetitions

    return {
        "status": "completed_with_numeric_failures" if failures else "completed",
        "condition_count": completed,
        "condition_failures": failures,
        "total_synapse_presentations": total_presentations,
        "synapse_counts": counts,
        "rules": list(rules),
        "seeds": seeds,
        "jitter_levels_ms": list(jitters),
        "order_noise_levels": list(noises),
        "repetitions": repetitions,
        "learning_rate": learning_rate,
        "tau_ms": tau_ms,
        "training_lag_centers_ms": [5.0, 15.0, 25.0],
        "heldout_lags_ms": [8.0, 18.0, 32.0],
        "interpretation_limit": "local synaptic rule verification; no network task or language generalization",
    }
