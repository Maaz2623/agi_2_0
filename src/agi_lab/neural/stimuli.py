"""Deterministic, varied synthetic temporal drives for mechanism tests."""

from __future__ import annotations

import numpy as np


STIMULUS_FAMILIES = (
    "step_pulse",
    "paired_pulses",
    "ramp",
    "chirp",
    "ou_fast",
    "ou_slow",
    "compound",
    "amplitude_shift",
)


def _ou_signal(steps: int, dt_ms: float, seed: int, tau_ms: float, mean: float = 0.9, sigma: float = 0.38) -> np.ndarray:
    rng = np.random.default_rng(seed)
    signal = np.empty(steps, dtype=np.float64)
    signal[0] = mean
    alpha = np.exp(-dt_ms / tau_ms)
    noise_scale = sigma * np.sqrt(max(0.0, 1.0 - alpha * alpha))
    for index in range(1, steps):
        signal[index] = mean + alpha * (signal[index - 1] - mean) + noise_scale * rng.standard_normal()
    return np.clip(signal, 0.0, 2.5)


def make_stimulus(name: str, *, steps: int, dt_ms: float, seed: int) -> np.ndarray:
    """Make a normalized drive envelope in [0, 2.5] at a fixed millisecond step."""
    if steps < 1 or dt_ms <= 0:
        raise ValueError("steps and dt_ms must be positive")
    time_ms = np.arange(steps, dtype=np.float64) * dt_ms
    duration = steps * dt_ms
    signal = np.zeros(steps, dtype=np.float64)

    if name == "step_pulse":
        segments = ((100, 250, 1.0), (400, 450, 1.7), (650, 980, 0.55), (1200, 1450, 1.25), (1650, 1850, 0.8))
        for start, end, level in segments:
            mask = (time_ms >= start) & (time_ms < min(end, duration))
            signal[mask] = level
    elif name == "paired_pulses":
        cursor = 100.0
        for gap in (5.0, 15.0, 40.0, 100.0, 250.0):
            for offset in (0.0, gap):
                mask = (time_ms >= cursor + offset) & (time_ms < cursor + offset + 5.0)
                signal[mask] = 1.0
            cursor += gap + 160.0
    elif name == "ramp":
        phase = np.mod(time_ms, 800.0) / 800.0
        triangle = np.where(phase < 0.5, phase * 2.0, (1.0 - phase) * 2.0)
        signal = 0.15 + 1.7 * triangle
    elif name == "chirp":
        t = time_ms / 1000.0
        duration_s = max(duration / 1000.0, dt_ms / 1000.0)
        f0, f1 = 0.5, 18.0
        phase = 2.0 * np.pi * (f0 * t + (f1 - f0) * t * t / (2.0 * duration_s))
        signal = 0.9 + 0.75 * np.sin(phase)
    elif name == "ou_fast":
        signal = _ou_signal(steps, dt_ms, seed, tau_ms=10.0)
    elif name == "ou_slow":
        signal = _ou_signal(steps, dt_ms, seed, tau_ms=100.0)
    elif name == "compound":
        rng = np.random.default_rng(seed)
        chunk = max(1, steps // 8)
        components = ["pulse", "ramp", "noise", "chirp", "silence", "pulse", "ramp", "noise"]
        order = rng.permutation(len(components))
        for slot, component_index in enumerate(order):
            start = slot * chunk
            end = steps if slot == len(order) - 1 else min(steps, start + chunk)
            local_t = np.arange(end - start, dtype=np.float64) * dt_ms
            kind = components[component_index]
            if kind == "pulse":
                local = np.where((local_t % 100.0) < 15.0, 1.5, 0.0)
            elif kind == "ramp":
                local = np.linspace(0.1, 1.8, end - start, dtype=np.float64)
            elif kind == "noise":
                local = _ou_signal(end - start, dt_ms, seed + slot + 1, tau_ms=25.0)
            elif kind == "chirp":
                local = 0.9 + 0.75 * np.sin(2.0 * np.pi * 6.0 * local_t / 1000.0)
            else:
                local = np.zeros(end - start, dtype=np.float64)
            signal[start:end] = local
    elif name == "amplitude_shift":
        levels = (0.25, 0.75, 1.25, 2.0, 2.5)
        segment = max(1, steps // len(levels))
        for idx, level in enumerate(levels):
            start = idx * segment
            end = steps if idx == len(levels) - 1 else min(steps, start + segment)
            signal[start:end] = level
    else:
        raise ValueError(f"Unknown stimulus family {name!r}; expected one of {STIMULUS_FAMILIES}")

    return np.clip(signal, 0.0, 2.5)
