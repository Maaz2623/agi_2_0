from __future__ import annotations

import numpy as np
from dataclasses import replace
from pathlib import Path
import json

from agi_lab.config import load_config
from agi_lab.neural.models import MODEL_NAMES, calibrate_izhikevich_current, lif_reference_current, simulate_population
from agi_lab.neural.network import _population_rate_cv_squared, make_random_outgoing_graph, simulate_ei_network
from agi_lab.neural.network_experiment import run_sparse_ei_propagation
from agi_lab.neural.stimuli import STIMULUS_FAMILIES, make_stimulus
from agi_lab.runner import run_experiment
from agi_lab.runtime import normalize_process_cpu_percent


def test_all_temporal_stimulus_families_are_bounded_and_seeded() -> None:
    for family in STIMULUS_FAMILIES:
        first = make_stimulus(family, steps=400, dt_ms=1.0, seed=19)
        second = make_stimulus(family, steps=400, dt_ms=1.0, seed=19)
        assert first.shape == (400,)
        assert np.array_equal(first, second)
        assert np.isfinite(first).all()
        assert first.min() >= 0
        assert first.max() <= 2.5


def test_reference_calibration_is_finite_and_positive() -> None:
    lif_current = lif_reference_current(10.0)
    assert lif_current > 1.0
    lif_reference_response = simulate_population(
        "lif", np.ones(2000), population_size=1, seed=5,
        reference_current=lif_current, heterogeneity=0.0,
    )
    assert 7.0 <= lif_reference_response["mean_rate_hz"] <= 13.0
    izh_current = calibrate_izhikevich_current(10.0, duration_ms=2000)
    assert 0 < izh_current < 30.0
    reference_response = simulate_population(
        "izhikevich", np.ones(2000), population_size=1, seed=5,
        reference_current=izh_current,
    )
    assert 7.0 <= reference_response["mean_rate_hz"] <= 13.0


def test_candidate_models_process_heldout_drives_without_numeric_failures() -> None:
    envelope = make_stimulus("chirp", steps=600, dt_ms=1.0, seed=7)
    references = {
        "rate": 1.0,
        "lif": lif_reference_current(),
        "izhikevich": calibrate_izhikevich_current(duration_ms=2000),
    }
    for model in MODEL_NAMES:
        result = simulate_population(
            model,
            envelope,
            population_size=128,
            seed=7,
            reference_current=references[model],
        )
        assert result["finite_failures"] == 0
        assert np.isfinite(result["mean_rate_hz"])
        assert np.isfinite(result["response_correlation"])
        if model != "rate":
            assert np.isfinite(result["isi_cv_mean"])
        assert 0 <= result["silent_or_low_fraction"] <= 1
        assert result["neuron_steps_per_second"] > 0


def test_cpu_scale_smoke_reaches_ten_thousand_units() -> None:
    envelope = make_stimulus("ou_slow", steps=300, dt_ms=1.0, seed=23)
    result = simulate_population(
        "lif",
        envelope,
        population_size=10_000,
        seed=23,
        reference_current=lif_reference_current(),
    )
    assert result["population_size"] == 10_000
    assert result["finite_failures"] == 0
    assert len(result["rate_trace_hz"]) == 30


def test_process_cpu_percentage_is_normalized_to_host_capacity() -> None:
    assert normalize_process_cpu_percent(800.0, logical_cpus=8) == 100.0
    assert normalize_process_cpu_percent(100.0, logical_cpus=8) == 12.5


def test_rate_unit_quiet_fraction_uses_time_averaged_response() -> None:
    envelope = np.zeros(1000, dtype=np.float64)
    envelope[-1] = 2.5
    result = simulate_population("rate", envelope, population_size=1, seed=1, heterogeneity=0.0)
    assert result["silent_or_low_fraction"] == 1.0


def test_neural_experiment_runs_through_the_integrated_runner(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "neural_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == 30
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] > 100


def test_sparse_ei_graph_is_seeded_sparse_and_has_no_self_edges() -> None:
    first = make_random_outgoing_graph(100, 16, seed=29)
    second = make_random_outgoing_graph(100, 16, seed=29)
    assert first.shape == (100, 16)
    assert np.array_equal(first, second)
    assert all(source not in first[source] for source in range(100))
    assert all(np.unique(first[source]).size == 16 for source in range(100))


def test_disconnected_ei_control_does_not_recruit_undriven_cells() -> None:
    graph = make_random_outgoing_graph(1000, 32, seed=11)
    drive = make_stimulus("step_pulse", steps=600, dt_ms=1.0, seed=11)
    result = simulate_ei_network(
        drive, population_size=1000, seed=11, graph=graph, coupling_scale=0.0
    )
    assert result["input_spikes"] > 0
    assert result["downstream_spikes"] == 0
    assert result["downstream_recruitment_fraction"] == 0.0
    assert result["finite_failures"] == 0


def test_population_rate_cv_squared_is_comparable_across_population_scale() -> None:
    base = np.array([2.0, 4.0, 6.0])
    scaled = 100.0 * base
    base_value = _population_rate_cv_squared(base)
    scaled_value = _population_rate_cv_squared(scaled)
    assert np.isclose(base_value, scaled_value)


def test_sparse_ei_recurrence_can_propagate_past_direct_input() -> None:
    graph = make_random_outgoing_graph(1000, 32, seed=11)
    drive = make_stimulus("step_pulse", steps=1000, dt_ms=1.0, seed=11)
    result = simulate_ei_network(
        drive, population_size=1000, seed=11, graph=graph, coupling_scale=1.0
    )
    assert result["downstream_spikes"] > 0
    assert result["downstream_recruitment_fraction"] > 0
    assert result["finite_failures"] == 0
    assert result["edge_count"] == 32_000


def test_sparse_ei_experiment_runs_through_integrated_runner(tmp_path: Path) -> None:
    config_path = Path(__file__).resolve().parents[1] / "configs" / "neural_ei_smoke.toml"
    config = replace(load_config(config_path), output_root=str(tmp_path / "runs"))
    run_dir = run_experiment(config, config_path=config_path)
    record = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert record["status"] == "completed"
    assert record["result"]["condition_count"] == 8
    assert record["result"]["condition_failures"] == 0
    assert record["metric_events"] == 8 * 13
