"""Vectorized CPU populations for rate, LIF, and Izhikevich response tests."""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np


MODEL_NAMES = ("rate", "lif", "izhikevich")


def lif_reference_current(target_rate_hz: float = 10.0, tau_m_ms: float = 20.0, refractory_ms: float = 2.0) -> float:
    if target_rate_hz <= 0 or target_rate_hz * refractory_ms >= 1000:
        raise ValueError("target_rate_hz must be positive and below the refractory limit")
    exponent = -(1000.0 / target_rate_hz - refractory_ms) / tau_m_ms
    denominator = 1.0 - math.exp(exponent)
    return 1.0 / denominator


def _izh_step(v: float, u: float, current: float, a: float = 0.02, b: float = 0.2, c: float = -65.0, d: float = 8.0, dt_ms: float = 1.0) -> tuple[float, float, bool]:
    half = dt_ms * 0.5
    v += half * (0.04 * v * v + 5.0 * v + 140.0 - u + current)
    v += half * (0.04 * v * v + 5.0 * v + 140.0 - u + current)
    u += dt_ms * a * (b * v - u)
    fired = v >= 30.0
    if fired:
        v = c
        u += d
    return v, u, fired


def calibrate_izhikevich_current(target_rate_hz: float = 10.0, duration_ms: int = 4000, dt_ms: float = 1.0) -> float:
    """Bisection calibration on a single constant drive; evaluation stimuli stay untouched."""
    if target_rate_hz <= 0 or duration_ms <= 0 or dt_ms <= 0:
        raise ValueError("calibration rate, duration, and timestep must be positive")
    steps = int(duration_ms / dt_ms)
    if steps < 1:
        raise ValueError("calibration duration must include at least one timestep")

    def rate_for(current: float) -> float:
        v, u, spike_count = -65.0, -65.0 * 0.2, 0
        for _ in range(steps):
            v, u, fired = _izh_step(v, u, current, dt_ms=dt_ms)
            spike_count += int(fired)
        return spike_count * 1000.0 / duration_ms

    lo, hi = 0.0, 30.0
    if rate_for(hi) < target_rate_hz:
        raise ValueError("target rate is above the calibration range")
    for _ in range(24):
        mid = (lo + hi) * 0.5
        if rate_for(mid) < target_rate_hz:
            lo = mid
        else:
            hi = mid
    return (lo + hi) * 0.5


def _correlation_and_lag(response: np.ndarray, drive: np.ndarray, bin_ms: float, max_lag_ms: float = 100.0) -> tuple[float, float]:
    if response.size < 3 or drive.size < 3 or np.std(response) == 0 or np.std(drive) == 0:
        return 0.0, 0.0
    max_lag = min(int(max_lag_ms / bin_ms), response.size - 2)
    best_corr, best_lag = -1.0, 0
    for lag in range(-max_lag, max_lag + 1):
        if lag < 0:
            x, y = response[:lag], drive[-lag:]
        elif lag > 0:
            x, y = response[lag:], drive[:-lag]
        else:
            x, y = response, drive
        if x.size < 3 or np.std(x) == 0 or np.std(y) == 0:
            continue
        corr = float(np.corrcoef(x, y)[0, 1])
        if corr > best_corr:
            best_corr, best_lag = corr, lag
    return max(0.0, best_corr), float(best_lag * bin_ms)


def simulate_population(
    model: str,
    drive_envelope: np.ndarray,
    *,
    population_size: int,
    seed: int,
    dt_ms: float = 1.0,
    bin_ms: float = 10.0,
    reference_current: float | None = None,
    target_rate_hz: float = 10.0,
    heterogeneity: float = 0.05,
) -> dict[str, Any]:
    """Simulate one independent population and return online aggregate summaries."""
    if model not in MODEL_NAMES:
        raise ValueError(f"Unknown model {model!r}; expected one of {MODEL_NAMES}")
    if population_size < 1 or dt_ms <= 0 or bin_ms < dt_ms:
        raise ValueError("population_size/dt_ms/bin_ms are invalid")
    if drive_envelope.ndim != 1 or drive_envelope.size < 1 or not np.isfinite(drive_envelope).all():
        raise ValueError("drive_envelope must be a non-empty finite one-dimensional array")
    if heterogeneity < 0 or heterogeneity > 0.5:
        raise ValueError("heterogeneity must be in [0, 0.5]")
    rng = np.random.default_rng(seed)
    n = population_size
    duration_ms = drive_envelope.size * dt_ms
    bin_steps = max(1, round(bin_ms / dt_ms))
    bin_count = math.ceil(drive_envelope.size / bin_steps)
    rate_trace = np.zeros(bin_count, dtype=np.float64)
    drive_trace = np.zeros(bin_count, dtype=np.float64)
    rate_sum_per_neuron = np.zeros(n, dtype=np.float64)
    gain = np.clip(rng.normal(1.0, heterogeneity, n), 0.25, 1.75)
    alive = np.ones(n, dtype=bool)
    spike_total = 0
    neuron_spike_counts = np.zeros(n, dtype=np.uint32)
    silent_or_low_count: np.ndarray | None = None
    isi_sum = np.zeros(n, dtype=np.float64)
    isi_sq_sum = np.zeros(n, dtype=np.float64)
    isi_count = np.zeros(n, dtype=np.uint32)
    interval_count_total = 0
    short_isi_count = 0
    last_spike = np.full(n, -1.0, dtype=np.float64)
    finite_failures = 0
    max_abs_state = 0.0
    started = time.perf_counter()

    if model == "rate":
        tau = np.clip(rng.normal(20.0, 20.0 * heterogeneity, n), 1.0, 100.0)
        rate_state = np.zeros(n, dtype=np.float64)
        alpha = 1.0 - np.exp(-dt_ms / tau)
        for step, envelope in enumerate(drive_envelope):
            target = np.minimum(200.0, target_rate_hz * float(envelope) * gain)
            rate_state += alpha * (target - rate_state)
            invalid = alive & ~np.isfinite(rate_state)
            if invalid.any():
                finite_failures += int(invalid.sum())
                alive[invalid] = False
                rate_state[invalid] = 0.0
            rate_state[~alive] = 0.0
            max_abs_state = max(max_abs_state, float(rate_state.max(initial=0.0)))
            rate_sum_per_neuron += rate_state
            bin_index = min(step // bin_steps, bin_count - 1)
            rate_trace[bin_index] += float(rate_state.mean())
            drive_trace[bin_index] += float(envelope)
        rates = rate_state
        silent_or_low_count = rates < 1.0
    elif model == "lif":
        ref_current = reference_current or lif_reference_current(target_rate_hz)
        tau = np.clip(rng.normal(20.0, 20.0 * heterogeneity, n), 1.0, 100.0)
        threshold = np.clip(rng.normal(1.0, heterogeneity * 0.2, n), 0.7, 1.3)
        voltage = np.zeros(n, dtype=np.float64)
        refractory_steps = np.zeros(n, dtype=np.int16)
        decays = np.exp(-dt_ms / tau)
        drive_scale = ref_current * gain
        for step, envelope in enumerate(drive_envelope):
            active = alive & (refractory_steps == 0)
            indices = np.flatnonzero(active)
            if indices.size:
                voltage[indices] = voltage[indices] * decays[indices] + drive_scale[indices] * float(envelope) * (1.0 - decays[indices])
            invalid = alive & ~np.isfinite(voltage)
            if invalid.any():
                finite_failures += int(invalid.sum())
                alive[invalid] = False
                voltage[invalid] = 0.0
            fired = active & alive & (voltage >= threshold)
            spike_indices = np.flatnonzero(fired)
            if spike_indices.size:
                has_last = last_spike[spike_indices] >= 0
                intervals = step * dt_ms - last_spike[spike_indices]
                observed = intervals[has_last]
                observed_indices = spike_indices[has_last]
                isi_sum[observed_indices] += observed
                isi_sq_sum[observed_indices] += np.square(observed)
                isi_count[observed_indices] += 1
                interval_count_total += int(observed.size)
                short_isi_count += int(np.count_nonzero(observed < 10.0))
                last_spike[spike_indices] = step * dt_ms
                voltage[spike_indices] = 0.0
                neuron_spike_counts[spike_indices] += 1
            refractory_steps[refractory_steps > 0] -= 1
            if spike_indices.size:
                refractory_steps[spike_indices] = max(1, round(2.0 / dt_ms))
            spike_total += int(spike_indices.size)
            bin_index = min(step // bin_steps, bin_count - 1)
            rate_trace[bin_index] += spike_indices.size * 1000.0 / (n * dt_ms)
            drive_trace[bin_index] += float(envelope)
            max_abs_state = max(max_abs_state, float(np.max(np.abs(voltage), initial=0.0)))
        mean_rate = spike_total * 1000.0 / (n * duration_ms)
        silent_or_low_count = None
    else:
        ref_current = reference_current if reference_current is not None else calibrate_izhikevich_current(target_rate_hz)
        a = np.clip(rng.normal(0.02, 0.02 * heterogeneity, n), 0.005, 0.08)
        b = np.clip(rng.normal(0.2, 0.2 * heterogeneity, n), 0.05, 0.4)
        c = rng.normal(-65.0, 0.5 * heterogeneity, n)
        d = np.clip(rng.normal(8.0, 8.0 * heterogeneity, n), 0.0, 20.0)
        voltage = np.full(n, -65.0, dtype=np.float64)
        recovery = b * voltage
        drive_scale = ref_current * gain
        half = 0.5 * dt_ms
        for step, envelope in enumerate(drive_envelope):
            current = drive_scale * float(envelope)
            with np.errstate(over="ignore", invalid="ignore"):
                voltage += half * (0.04 * voltage * voltage + 5.0 * voltage + 140.0 - recovery + current)
                voltage += half * (0.04 * voltage * voltage + 5.0 * voltage + 140.0 - recovery + current)
                recovery += dt_ms * a * (b * voltage - recovery)
            invalid = alive & (~np.isfinite(voltage) | ~np.isfinite(recovery))
            if invalid.any():
                finite_failures += int(invalid.sum())
                alive[invalid] = False
                voltage[invalid] = -65.0
                recovery[invalid] = 0.0
            fired = alive & (voltage >= 30.0)
            spike_indices = np.flatnonzero(fired)
            if spike_indices.size:
                has_last = last_spike[spike_indices] >= 0
                intervals = step * dt_ms - last_spike[spike_indices]
                observed = intervals[has_last]
                observed_indices = spike_indices[has_last]
                isi_sum[observed_indices] += observed
                isi_sq_sum[observed_indices] += np.square(observed)
                isi_count[observed_indices] += 1
                interval_count_total += int(observed.size)
                short_isi_count += int(np.count_nonzero(observed < 10.0))
                last_spike[spike_indices] = step * dt_ms
                voltage[spike_indices] = c[spike_indices]
                recovery[spike_indices] += d[spike_indices]
                neuron_spike_counts[spike_indices] += 1
            spike_total += int(spike_indices.size)
            bin_index = min(step // bin_steps, bin_count - 1)
            rate_trace[bin_index] += spike_indices.size * 1000.0 / (n * dt_ms)
            drive_trace[bin_index] += float(envelope)
            max_abs_state = max(max_abs_state, float(np.max(np.abs(voltage[alive]), initial=0.0)))
        mean_rate = spike_total * 1000.0 / (n * duration_ms)
        silent_or_low_count = None

    elapsed = max(time.perf_counter() - started, 1e-12)
    bin_observations = np.maximum(np.bincount(np.minimum(np.arange(drive_envelope.size) // bin_steps, bin_count - 1), minlength=bin_count), 1)
    rate_trace /= bin_observations
    drive_trace /= bin_observations
    corr, lag_ms = _correlation_and_lag(rate_trace, drive_trace, bin_ms)
    has_repeated_intervals = isi_count > 1
    isi_mean = np.divide(isi_sum, isi_count, out=np.zeros(n, dtype=np.float64), where=isi_count > 0)
    isi_var = np.divide(isi_sq_sum, isi_count, out=np.zeros(n, dtype=np.float64), where=isi_count > 0) - np.square(isi_mean)
    isi_var = np.maximum(isi_var, 0.0)
    isi_cv_per_neuron = np.divide(np.sqrt(isi_var), isi_mean, out=np.zeros(n, dtype=np.float64), where=isi_mean > 0)
    isi_cv_mean = float(np.mean(isi_cv_per_neuron[has_repeated_intervals])) if has_repeated_intervals.any() else 0.0
    mean_rate = float(np.mean(rate_trace)) if model == "rate" else float(mean_rate)
    if model == "rate":
        average_rates = rate_sum_per_neuron / drive_envelope.size
        silent_fraction = float(np.mean(average_rates < 1.0))
        high_rate_fraction = float(np.mean(average_rates > 100.0))
    else:
        individual_rates = neuron_spike_counts * 1000.0 / duration_ms
        silent_fraction = float(np.mean(neuron_spike_counts == 0))
        high_rate_fraction = float(np.mean(individual_rates > 100.0))
    return {
        "model": model,
        "population_size": n,
        "duration_ms": duration_ms,
        "mean_rate_hz": mean_rate,
        "response_correlation": corr,
        "response_lag_ms": lag_ms,
        "isi_cv_mean": isi_cv_mean if model != "rate" else None,
        "short_isi_fraction": short_isi_count / interval_count_total if interval_count_total else 0.0,
        "silent_or_low_fraction": silent_fraction,
        "high_rate_fraction": high_rate_fraction,
        "spike_count": spike_total if model != "rate" else None,
        "finite_failures": finite_failures,
        "max_abs_state": max_abs_state,
        "elapsed_seconds": elapsed,
        "neuron_steps_per_second": n * drive_envelope.size / elapsed,
        "rate_trace_hz": rate_trace.tolist(),
        "drive_trace": drive_trace.tolist(),
        "reference_current": reference_current,
    }
