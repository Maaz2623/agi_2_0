from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from agi_lab.config import load_config
from agi_lab.neural.plasticity import RULE_NAMES, _binary_auc, simulate_pair_plasticity
from agi_lab.runner import run_experiment


def test_pair_stdp_stores_temporal_order_at_scale() -> None:
    result = simulate_pair_plasticity(
        synapse_count=10_000,
        seed=11,
        rule="pair_stdp",
        jitter_ms=2.0,
        order_noise=0.1,
        repetitions=200,
    )
    assert result["weight_auc"] > 0.9
    assert result["weight_separation"] > 0.5
    assert result["finite_failures"] == 0
    assert result["synapse_presentations_per_second"] > 0


@pytest.mark.parametrize("rule", ["symmetric_hebb", "no_learning"])
def test_order_insensitive_and_no_learning_controls_do_not_separate_order(rule: str) -> None:
    result = simulate_pair_plasticity(
        synapse_count=4000,
        seed=23,
        rule=rule,
        jitter_ms=2.0,
        order_noise=0.0,
        repetitions=200,
    )
    assert 0.48 <= result["weight_auc"] <= 0.52
    assert abs(result["weight_separation"]) < 0.01
    if rule == "no_learning":
        assert result["weight_at_lower_bound_fraction"] == 0.0
        assert result["weight_at_upper_bound_fraction"] == 0.0


def test_pair_stdp_noise_reduces_temporal_order_separation() -> None:
    clean = simulate_pair_plasticity(
        synapse_count=5000, seed=31, rule="pair_stdp", jitter_ms=2.0,
        order_noise=0.0, repetitions=200,
    )
    noisy = simulate_pair_plasticity(
        synapse_count=5000, seed=31, rule="pair_stdp", jitter_ms=2.0,
        order_noise=0.4, repetitions=200,
    )
    assert clean["weight_separation"] > noisy["weight_separation"]


def test_auc_handles_tied_and_separated_scores() -> None:
    labels = np.array([True, True, False, False])
    assert _binary_auc(np.array([1.0, 1.0, 0.0, 0.0]), labels) == 1.0
    assert _binary_auc(np.array([0.0, 0.0, 1.0, 1.0]), labels) == 0.0
    assert _binary_auc(np.ones(4), labels) == 0.5


def test_pair_plasticity_is_seeded_and_weights_stay_bounded() -> None:
    kwargs = dict(synapse_count=1000, seed=19, rule="pair_stdp", jitter_ms=5.0, order_noise=0.3)
    first = simulate_pair_plasticity(**kwargs)
    second = simulate_pair_plasticity(**kwargs)
    assert first["weight_auc"] == second["weight_auc"]
    assert first["mean_weight_pre_before_post"] == second["mean_weight_pre_before_post"]
    assert 0 <= first["weight_at_lower_bound_fraction"] <= 1
    assert 0 <= first["weight_at_upper_bound_fraction"] <= 1
    assert first["finite_failures"] == 0


def test_pair_plasticity_integrates_with_the_run_recorder(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "plasticity_pair_stdp_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == len(RULE_NAMES)
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] == len(RULE_NAMES) * 10
