"""Sparse recurrent excitatory/inhibitory LIF network for CPU experiments."""

from __future__ import annotations

import time
from typing import Any

import numpy as np


def _population_rate_cv_squared(bin_counts: np.ndarray) -> float:
    """Return squared CV of binned population counts, invariant to population scale."""
    mean_count = float(np.mean(bin_counts)) if bin_counts.size else 0.0
    return float(np.var(bin_counts) / (mean_count * mean_count)) if mean_count > 0 else 0.0


def make_random_outgoing_graph(population_size: int, out_degree: int, seed: int) -> np.ndarray:
    """Return fixed-outdegree targets, excluding self connections and multapses."""
    if population_size < 2 or out_degree < 1 or out_degree >= population_size:
        raise ValueError("require population_size >= 2 and 1 <= out_degree < population_size")
    rng = np.random.default_rng(seed)
    targets = np.empty((population_size, out_degree), dtype=np.int32)
    for source in range(population_size):
        chosen = rng.choice(population_size - 1, size=out_degree, replace=False)
        targets[source] = chosen + (chosen >= source)
    return targets


def simulate_ei_network(
    drive_envelope: np.ndarray,
    *,
    population_size: int,
    seed: int,
    graph: np.ndarray | None = None,
    out_degree: int = 32,
    input_fraction: float = 0.05,
    input_current: float = 6.0,
    excitatory_weight: float = 0.35,
    inhibitory_weight: float = 1.4,
    inhibitory_gain: float = 1.0,
    coupling_scale: float = 1.0,
    dt_ms: float = 1.0,
    bin_ms: float = 10.0,
) -> dict[str, Any]:
    """Simulate one sparse E/I LIF network and return aggregate response metrics."""
    if population_size < 20 or population_size % 5:
        raise ValueError("population_size must be >= 20 and divisible by 5 for an 80/20 E/I split")
    if drive_envelope.ndim != 1 or drive_envelope.size < 1 or not np.isfinite(drive_envelope).all():
        raise ValueError("drive_envelope must be a non-empty finite one-dimensional array")
    if np.any(drive_envelope < 0) or np.any(drive_envelope > 2.5):
        raise ValueError("drive_envelope values must be in [0, 2.5]")
    if not 0.0 < input_fraction < 1.0 or min(dt_ms, bin_ms) <= 0 or bin_ms < dt_ms:
        raise ValueError("input_fraction, dt_ms, and bin_ms are invalid")
    if min(excitatory_weight, inhibitory_weight, inhibitory_gain, coupling_scale) < 0:
        raise ValueError("synaptic weights and coupling scales must be non-negative")
    n, n_exc = population_size, population_size * 4 // 5
    adjacency = graph if graph is not None else make_random_outgoing_graph(n, out_degree, seed)
    if adjacency.shape[0] != n or adjacency.ndim != 2 or np.any(adjacency < 0) or np.any(adjacency >= n):
        raise ValueError("graph must be a valid [population_size, out_degree] target array")
    rng = np.random.default_rng(seed + 1777)
    excitatory = np.arange(n) < n_exc
    input_count = max(1, round(n_exc * input_fraction))
    input_cells = np.sort(rng.choice(n_exc, size=input_count, replace=False))
    input_mask = np.zeros(n, dtype=bool)
    input_mask[input_cells] = True

    dt = float(dt_ms)
    tau_m, tau_syn = 20.0, 5.0
    decay_m = np.exp(-dt / tau_m)
    decay_syn = np.exp(-dt / tau_syn)
    refractory_steps = max(1, round(2.0 / dt))
    voltage = np.zeros(n, dtype=np.float64)
    current_e = np.zeros(n, dtype=np.float64)
    current_i = np.zeros(n, dtype=np.float64)
    refractory = np.zeros(n, dtype=np.int16)
    alive = np.ones(n, dtype=bool)
    fired_any = np.zeros(n, dtype=bool)
    steps = drive_envelope.size
    bin_steps = max(1, round(bin_ms / dt))
    bin_count = int(np.ceil(steps / bin_steps))
    pop_counts = np.zeros(bin_count, dtype=np.float64)
    exc_spikes = inh_spikes = input_spikes = downstream_spikes = 0
    finite_failures = 0
    max_abs_voltage = 0.0
    started = time.perf_counter()

    for step, envelope in enumerate(drive_envelope):
        current_e *= decay_syn
        current_i *= decay_syn
        active = alive & (refractory == 0)
        external = np.zeros(n, dtype=np.float64)
        external[input_cells] = input_current * float(envelope)
        voltage[active] = decay_m * voltage[active] + (1.0 - decay_m) * (
            current_e[active] - current_i[active] + external[active]
        )
        invalid = alive & ~np.isfinite(voltage)
        if invalid.any():
            finite_failures += int(invalid.sum())
            alive[invalid] = False
            voltage[invalid] = 0.0
        max_abs_voltage = max(max_abs_voltage, float(np.max(np.abs(voltage[alive]), initial=0.0)))
        fired = alive & active & (voltage >= 1.0)
        indices = np.flatnonzero(fired)
        if indices.size:
            e_indices = indices[excitatory[indices]]
            i_indices = indices[~excitatory[indices]]
            if coupling_scale > 0:
                if e_indices.size:
                    targets = adjacency[e_indices].reshape(-1)
                    np.add.at(current_e, targets, excitatory_weight * coupling_scale)
                if i_indices.size:
                    targets = adjacency[i_indices].reshape(-1)
                    np.add.at(current_i, targets, inhibitory_weight * inhibitory_gain * coupling_scale)
            fired_any[indices] = True
            input_spikes += int(input_mask[indices].sum())
            downstream_spikes += int((~input_mask[indices]).sum())
            exc_spikes += int(e_indices.size)
            inh_spikes += int(i_indices.size)
            voltage[indices] = 0.0
            refractory[indices] = refractory_steps
        refractory[refractory > 0] -= 1
        pop_counts[min(step // bin_steps, bin_count - 1)] += indices.size

    elapsed = max(time.perf_counter() - started, 1e-12)
    non_input_count = n - input_count
    downstream_rate = downstream_spikes * 1000.0 / (non_input_count * steps * dt)
    population_rate_cv_squared = _population_rate_cv_squared(pop_counts)
    return {
        "population_size": n,
        "excitatory_count": n_exc,
        "inhibitory_count": n - n_exc,
        "out_degree": int(adjacency.shape[1]),
        "edge_count": int(adjacency.size),
        "input_cell_count": input_count,
        "input_spikes": input_spikes,
        "downstream_spikes": downstream_spikes,
        "downstream_spikes_per_input_cell_spike": downstream_spikes / max(input_spikes, 1),
        "downstream_recruitment_fraction": float(fired_any[~input_mask].mean()),
        "downstream_mean_rate_hz": downstream_rate,
        "excitatory_mean_rate_hz": exc_spikes * 1000.0 / (n_exc * steps * dt),
        "inhibitory_mean_rate_hz": inh_spikes * 1000.0 / ((n - n_exc) * steps * dt),
        "population_rate_cv_squared_10ms": population_rate_cv_squared,
        "finite_failures": finite_failures,
        "max_abs_voltage": max_abs_voltage,
        "elapsed_seconds": elapsed,
        "neuron_steps_per_second": n * steps / elapsed,
        "synaptic_events_per_second": (exc_spikes + inh_spikes) * adjacency.shape[1] / elapsed,
    }
