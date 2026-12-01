"""Scale experiment for sparse recurrent E/I signal propagation."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from .network import make_random_outgoing_graph, simulate_ei_network
from .stimuli import make_stimulus


def run_sparse_ei_propagation(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    sizes = [int(value) for value in parameters.get("population_sizes", [1000, 10_000, 50_000])]
    seeds = [int(value) for value in parameters.get("seeds", [11, 23, 47])]
    families = tuple(parameters.get("stimulus_families", ["step_pulse", "paired_pulses", "chirp", "ou_slow"]))
    coupling_conditions = tuple(parameters.get("coupling_conditions", [0.0, 0.5, 1.0, 2.0]))
    inhibitory_gains = tuple(parameters.get("inhibitory_gains", [0.5, 1.0, 2.0]))
    duration_ms = int(parameters.get("duration_ms", 1000))
    dt_ms = float(parameters.get("dt_ms", 1.0))
    out_degree = int(parameters.get("out_degree", 32))
    input_fraction = float(parameters.get("input_fraction", 0.05))
    input_current = float(parameters.get("input_current", 6.0))
    excitatory_weight = float(parameters.get("excitatory_weight", 0.35))
    inhibitory_weight = float(parameters.get("inhibitory_weight", 1.4))
    families_supported = {"step_pulse", "paired_pulses", "chirp", "ou_slow"}
    if not sizes or any(size < 20 or size % 5 for size in sizes):
        raise ValueError("population_sizes must contain values >=20 divisible by 5")
    if not seeds or not coupling_conditions or not inhibitory_gains or any(scale < 0 for scale in (*coupling_conditions, *inhibitory_gains)):
        raise ValueError("seeds, coupling_conditions, and inhibitory_gains must be non-empty and non-negative")
    if not set(families).issubset(families_supported):
        raise ValueError(f"stimulus_families must be selected from {sorted(families_supported)}")
    if duration_ms < 1 or dt_ms <= 0:
        raise ValueError("duration_ms and dt_ms must be positive")

    completed = failures = 0
    total_neuron_steps = total_edges = 0
    steps = int(duration_ms / dt_ms)
    for size in sizes:
        for run_seed in seeds:
            graph = make_random_outgoing_graph(size, out_degree, run_seed)
            for family_index, family in enumerate(families):
                stimulus_seed = run_seed + family_index * 1009
                drive = make_stimulus(family, steps=steps, dt_ms=dt_ms, seed=stimulus_seed)
                for coupling in coupling_conditions:
                    for gain in inhibitory_gains:
                        result = simulate_ei_network(
                            drive,
                            population_size=size,
                            seed=run_seed,
                            graph=graph,
                            out_degree=out_degree,
                            input_fraction=input_fraction,
                            input_current=input_current,
                            excitatory_weight=excitatory_weight,
                            inhibitory_weight=inhibitory_weight,
                            inhibitory_gain=gain,
                            coupling_scale=coupling,
                            dt_ms=dt_ms,
                        )
                        dimensions = {
                            "population_size": size,
                            "seed": run_seed,
                            "stimulus_family": family,
                            "coupling_scale": coupling,
                            "inhibitory_gain": gain,
                        }
                        for name in (
                            "input_spikes", "downstream_spikes", "downstream_spikes_per_input_cell_spike",
                            "downstream_recruitment_fraction", "downstream_mean_rate_hz",
                            "excitatory_mean_rate_hz", "inhibitory_mean_rate_hz",
                            "population_rate_cv_squared_10ms", "finite_failures", "max_abs_voltage",
                            "elapsed_seconds", "neuron_steps_per_second", "synaptic_events_per_second",
                        ):
                            emit_metric(name, result[name], step=completed, **dimensions)
                        completed += 1
                        failures += int(result["finite_failures"] > 0)
                        total_neuron_steps += size * steps
                        total_edges += result["edge_count"]

    return {
        "status": "completed_with_numeric_failures" if failures else "completed",
        "condition_count": completed,
        "condition_failures": failures,
        "total_neuron_steps": total_neuron_steps,
        "mean_graph_edges_per_condition": total_edges / max(completed, 1),
        "population_sizes": sizes,
        "seeds": seeds,
        "stimulus_families": list(families),
        "coupling_conditions": list(coupling_conditions),
        "inhibitory_gains": list(inhibitory_gains),
        "duration_ms": duration_ms,
        "dt_ms": dt_ms,
        "out_degree": out_degree,
        "input_fraction": input_fraction,
        "interpretation_limit": "synthetic signal propagation and stability; no synaptic learning or language generalization",
    }
