"""Scale and temporal-response characterization experiment."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from .models import MODEL_NAMES, calibrate_izhikevich_current, lif_reference_current, simulate_population
from .stimuli import STIMULUS_FAMILIES, make_stimulus


def run_temporal_population(
    *, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]
) -> dict[str, Any]:
    """Compare temporal responses across model families and CPU population sizes."""
    sizes = [int(value) for value in parameters.get("population_sizes", [1000, 10_000, 50_000, 100_000])]
    seeds = [int(value) for value in parameters.get("seeds", [seed, seed + 12, seed + 36])]
    models = tuple(parameters.get("models", MODEL_NAMES))
    families = tuple(parameters.get("stimulus_families", STIMULUS_FAMILIES))
    duration_ms = int(parameters.get("duration_ms", 2000))
    dt_ms = float(parameters.get("dt_ms", 1.0))
    bin_ms = float(parameters.get("bin_ms", 10.0))
    target_rate_hz = float(parameters.get("target_rate_hz", 10.0))
    heterogeneity = float(parameters.get("heterogeneity", 0.05))
    if not sizes or any(size < 1 for size in sizes):
        raise ValueError("population_sizes must be a non-empty list of positive integers")
    if not seeds:
        raise ValueError("seeds must be non-empty")
    if not set(models).issubset(MODEL_NAMES):
        raise ValueError(f"models must be selected from {MODEL_NAMES}")
    if not set(families).issubset(STIMULUS_FAMILIES):
        raise ValueError(f"stimulus_families must be selected from {STIMULUS_FAMILIES}")
    if duration_ms < 1 or dt_ms <= 0 or bin_ms < dt_ms:
        raise ValueError("duration_ms, dt_ms, and bin_ms are invalid")

    references = {
        "rate": 1.0,
        "lif": lif_reference_current(target_rate_hz),
        "izhikevich": calibrate_izhikevich_current(target_rate_hz, duration_ms=4000, dt_ms=dt_ms),
    }
    completed = 0
    failures = 0
    total_neuron_steps = 0
    steps = int(duration_ms / dt_ms)
    for model in models:
        for population_size in sizes:
            for stimulus_seed in seeds:
                for family_index, family in enumerate(families):
                    stimulus = make_stimulus(
                        family,
                        steps=steps,
                        dt_ms=dt_ms,
                        seed=stimulus_seed + family_index * 1009,
                    )
                    result = simulate_population(
                        model,
                        stimulus,
                        population_size=population_size,
                        seed=stimulus_seed,
                        dt_ms=dt_ms,
                        bin_ms=bin_ms,
                        reference_current=references[model],
                        target_rate_hz=target_rate_hz,
                        heterogeneity=heterogeneity,
                    )
                    dimensions = {
                        "model": model,
                        "population_size": population_size,
                        "seed": stimulus_seed,
                        "stimulus_family": family,
                    }
                    for metric in (
                        "mean_rate_hz",
                        "response_correlation",
                        "response_lag_ms",
                        "isi_cv_mean",
                        "short_isi_fraction",
                        "silent_or_low_fraction",
                        "high_rate_fraction",
                        "finite_failures",
                        "max_abs_state",
                        "elapsed_seconds",
                        "neuron_steps_per_second",
                    ):
                        value = result[metric]
                        if value is not None:
                            emit_metric(metric, value, step=completed, **dimensions)
                    completed += 1
                    failures += int(result["finite_failures"] > 0)
                    total_neuron_steps += population_size * steps

    return {
        "status": "completed_with_numeric_failures" if failures else "completed",
        "condition_count": completed,
        "condition_failures": failures,
        "total_neuron_steps": total_neuron_steps,
        "models": list(models),
        "population_sizes": sizes,
        "seeds": seeds,
        "stimulus_families": list(families),
        "duration_ms": duration_ms,
        "dt_ms": dt_ms,
        "target_rate_hz": target_rate_hz,
        "reference_currents": references,
        "stimulus_calibration_family": "constant reference drive only",
        "interpretation_limit": "synthetic temporal response robustness; not learning or language generalization",
    }
