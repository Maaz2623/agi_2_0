"""Local plasticity rules used in Milestone 3 experiments."""

from __future__ import annotations

import time
from typing import Any

import numpy as np


RULE_NAMES = ("pair_stdp", "symmetric_hebb", "no_learning")


def _binary_auc(scores: np.ndarray, positive: np.ndarray) -> float:
    """Compute ROC AUC using rank counts, including ties, without extra packages."""
    positive_count = int(np.count_nonzero(positive))
    negative_count = int(positive.size - positive_count)
    if positive_count == 0 or negative_count == 0:
        return 0.5
    order = np.argsort(scores, kind="mergesort")
    sorted_scores = scores[order]
    sorted_positive = positive[order].astype(np.int64)
    starts = np.r_[0, np.flatnonzero(sorted_scores[1:] != sorted_scores[:-1]) + 1]
    group_sizes = np.diff(np.r_[starts, sorted_scores.size])
    group_positives = np.add.reduceat(sorted_positive, starts)
    group_negatives = group_sizes - group_positives
    negative_below = np.cumsum(group_negatives) - group_negatives
    wins = np.sum(group_positives * (negative_below + 0.5 * group_negatives))
    return float(wins / (positive_count * negative_count))


def simulate_pair_plasticity(
    *,
    synapse_count: int,
    seed: int,
    rule: str,
    jitter_ms: float,
    order_noise: float,
    repetitions: int = 200,
    learning_rate: float = 0.01,
    tau_ms: float = 20.0,
) -> dict[str, Any]:
    """Train independent bounded synapses on noisy pair timing and evaluate order storage."""
    if synapse_count < 2 or repetitions < 1 or tau_ms <= 0 or learning_rate <= 0:
        raise ValueError("synapse_count/repetitions/tau_ms/learning_rate are invalid")
    if rule not in RULE_NAMES:
        raise ValueError(f"rule must be selected from {RULE_NAMES}")
    if jitter_ms < 0 or not 0 <= order_noise <= 1:
        raise ValueError("jitter_ms must be non-negative and order_noise must be in [0, 1]")

    rng = np.random.default_rng(seed)
    positive = np.zeros(synapse_count, dtype=bool)
    positive[: synapse_count // 2] = True
    rng.shuffle(positive)
    target_order = np.where(positive, 1.0, -1.0)
    weights = rng.uniform(0.45, 0.55, size=synapse_count)
    training_lags = np.array([5.0, 15.0, 25.0], dtype=np.float64)
    started = time.perf_counter()

    for _ in range(repetitions):
        lag = rng.choice(training_lags, size=synapse_count)
        if jitter_ms:
            lag += rng.uniform(-jitter_ms, jitter_ms, size=synapse_count)
        np.maximum(lag, 1.0, out=lag)
        observed_order = target_order.copy()
        reversed_pairs = rng.random(synapse_count) < order_noise
        observed_order[reversed_pairs] *= -1.0
        timing_strength = np.exp(-lag / tau_ms)
        if rule == "pair_stdp":
            weights += learning_rate * observed_order * timing_strength
        elif rule == "symmetric_hebb":
            # Matched pair co-activity potentiates regardless of temporal order.
            weights += learning_rate * timing_strength
        np.clip(weights, 0.0, 1.0, out=weights)

    # Test time intervals are not among the training lags; probes are measured on
    # copies conceptually and do not change the stored weights.
    heldout_lags = np.array([8.0, 18.0, 32.0], dtype=np.float64)
    heldout_strength = float(np.mean(np.exp(-heldout_lags / tau_ms)))
    if rule == "pair_stdp":
        plus = np.clip(weights + learning_rate * heldout_strength, 0.0, 1.0) - weights
        minus = np.clip(weights - learning_rate * heldout_strength, 0.0, 1.0) - weights
        heldout_delta_difference = float(np.mean(plus - minus))
    else:
        heldout_delta_difference = 0.0

    elapsed = max(time.perf_counter() - started, 1e-12)
    pre_mean = float(np.mean(weights[positive]))
    post_mean = float(np.mean(weights[~positive]))
    finite_failures = int(np.count_nonzero(~np.isfinite(weights)))
    return {
        "rule": rule,
        "synapse_count": synapse_count,
        "repetitions": repetitions,
        "weight_auc": _binary_auc(weights, positive),
        "mean_weight_pre_before_post": pre_mean,
        "mean_weight_post_before_pre": post_mean,
        "weight_separation": pre_mean - post_mean,
        "heldout_order_specific_delta": heldout_delta_difference,
        "weight_at_lower_bound_fraction": float(np.mean(weights <= 1e-12)),
        "weight_at_upper_bound_fraction": float(np.mean(weights >= 1.0 - 1e-12)),
        "finite_failures": finite_failures,
        "elapsed_seconds": elapsed,
        "synapse_presentations_per_second": synapse_count * repetitions / elapsed,
    }
