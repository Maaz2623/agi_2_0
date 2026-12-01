# Experiment index

Foundation validation is infrastructure verification, not a neural learning experiment.

| ID | Question / hypothesis | Status | Record | Result |
|---|---|---|---|---|
| E0001 | Runner records seeded runs, structured metrics, environment, failures; benchmark aggregator and scale stress work | Complete (infrastructure checks only) | [Record](experiments/E0001_foundation_validation.md) | 8 tests passed; 256 runs / 65,536 events |
| E0002 | Compare temporal response and CPU/RAM cost of rate, LIF, and Izhikevich populations across held-out synthetic stimuli and four sizes | Complete (isolated-unit characterization) | [Record](experiments/E0002_temporal_population_scale.md) | 288 conditions; 23.184B neuron-steps; zero numerical failures; does not test connectivity, learning, or language generalization |
| E0003 | Measure sparse recurrent E/I propagation, activity, stability, synchrony proxy, and CPU cost across sizes and temporal drives | Complete | [Record](experiments/E0003_sparse_ei_propagation.md) | 432 conditions through 50k cells / 1.6M edges; 8.784B neuron-steps; zero numerical failures; high-rate regimes mapped |

Use stable IDs such as `E0001_runner_smoke`; never reuse an ID. Link each entry to a self-contained record under `experiments/`.
