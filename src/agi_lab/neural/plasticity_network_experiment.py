"""Runner integration for large-scale recurrent temporal association."""

from __future__ import annotations

from typing import Any, Callable

from .plasticity_network import PLASTICITY_RULES, simulate_recurrent_association


def run_recurrent_temporal_association(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    sizes = [int(value) for value in parameters.get("population_sizes", [10_000, 50_000, 100_000])]
    seeds = [int(value) for value in parameters.get("seeds", [11, 23, 47, 71, 101])]
    rules = tuple(parameters.get("rules", PLASTICITY_RULES))
    if not sizes or any(size < 100 or size % 5 for size in sizes):
        raise ValueError("population_sizes must be non-empty, >=100, and divisible by five")
    if not seeds or not set(rules).issubset(PLASTICITY_RULES) or not rules:
        raise ValueError("seeds and supported rules must be non-empty")
    scalar_parameters = {
        "out_degree": int(parameters.get("out_degree", 32)),
        "event_group_fraction_of_excitatory": float(parameters.get("event_group_fraction_of_excitatory", 0.05)),
        "training_repetitions": int(parameters.get("training_repetitions", 50)),
        "interference_repetitions": int(parameters.get("interference_repetitions", 20)),
        "training_lags_ms": tuple(float(x) for x in parameters.get("training_lags_ms", [5.0, 15.0, 25.0])),
        "learning_rate": float(parameters.get("learning_rate", 0.01)),
        "tau_ms": float(parameters.get("tau_ms", 20.0)),
        "initial_weight": float(parameters.get("initial_weight", 0.35)),
        "weight_min": float(parameters.get("weight_min", 0.05)),
        "weight_max": float(parameters.get("weight_max", 0.70)),
        "excitatory_weight": float(parameters.get("excitatory_weight", 0.35)),
        "inhibitory_weight": float(parameters.get("inhibitory_weight", 1.4)),
        "inhibitory_gain": float(parameters.get("inhibitory_gain", 1.0)),
        "coupling_scale": float(parameters.get("coupling_scale", 1.0)),
        "input_current": float(parameters.get("input_current", 6.0)),
        "cue_duration_ms": int(parameters.get("cue_duration_ms", 10)),
        "recall_duration_ms": int(parameters.get("recall_duration_ms", 80)),
        "readout_start_ms": int(parameters.get("readout_start_ms", 10)),
        "dt_ms": float(parameters.get("dt_ms", 1.0)),
    }

    completed = failures = 0
    total_neuron_steps = total_edges = 0
    for size in sizes:
        for run_seed in seeds:
            for rule in rules:
                result = simulate_recurrent_association(
                    population_size=size,
                    seed=run_seed,
                    rule=rule,
                    **scalar_parameters,
                )
                dimensions = {"population_size": size, "seed": run_seed, "rule": rule}
                for name in (
                    "training_successor_accuracy", "post_interference_original_accuracy",
                    "post_interference_reverse_accuracy", "retention_ratio_after_interference",
                    "transition_frequency_accuracy", "mean_original_response_margin_hz",
                    "plastic_weight_lower_bound_fraction", "plastic_weight_upper_bound_fraction",
                    "plastic_weight_mean_abs_change", "training_edge_updates", "interference_edge_updates",
                    "mean_excitatory_rate_hz", "mean_inhibitory_rate_hz", "mean_recruitment_fraction",
                    "mean_rate_cv_squared_10ms", "max_abs_voltage", "finite_failures",
                    "elapsed_seconds", "neuron_steps", "neuron_steps_per_second",
                ):
                    emit_metric(name, result[name], step=completed, **dimensions)
                emit_metric("cycle", result["cycle"], step=completed, **dimensions)
                completed += 1
                failures += int(result["finite_failures"] > 0)
                total_neuron_steps += result["neuron_steps"]
                total_edges += result["edge_count"]

    return {
        "status": "completed_with_numeric_failures" if failures else "completed",
        "condition_count": completed,
        "condition_failures": failures,
        "population_sizes": sizes,
        "seeds": seeds,
        "rules": list(rules),
        "total_neuron_steps": total_neuron_steps,
        "mean_edges_per_condition": total_edges / max(completed, 1),
        "out_degree": scalar_parameters["out_degree"],
        "training_repetitions_per_transition": scalar_parameters["training_repetitions"],
        "interference_repetitions_per_transition": scalar_parameters["interference_repetitions"],
        "chance_accuracy": 0.25,
        "hypothesis_threshold_accuracy": 0.50,
        "interpretation_limit": "synthetic sequence association and interference; not language generalization",
    }
