# Experiment index

Foundation validation is infrastructure verification, not a neural learning experiment.

| ID | Question / hypothesis | Status | Record | Result |
|---|---|---|---|---|
| E0001 | Runner records seeded runs, structured metrics, environment, failures; benchmark aggregator and scale stress work | Complete (infrastructure checks only) | [Record](experiments/E0001_foundation_validation.md) | 8 tests passed; 256 runs / 65,536 events |
| E0002 | Compare temporal response and CPU/RAM cost of rate, LIF, and Izhikevich populations across held-out synthetic stimuli and four sizes | Complete (isolated-unit characterization) | [Record](experiments/E0002_temporal_population_scale.md) | 288 conditions; 23.184B neuron-steps; zero numerical failures; does not test connectivity, learning, or language generalization |
| E0003 | Measure sparse recurrent E/I propagation, activity, stability, synchrony proxy, and CPU cost across sizes and temporal drives | Complete | [Record](experiments/E0003_sparse_ei_propagation.md) | 432 conditions through 50k cells / 1.6M edges; 8.784B neuron-steps; zero numerical failures; high-rate regimes mapped |
| E0004 | Test whether pair-based STDP stores synthetic pre/post order under jitter and corrupted pairings | Complete; held-out timing claim inconclusive | [Record](experiments/E0004_pair_stdp_order_learning.md) | 243 conditions through 100k independent synapses; pair-STDP separated assigned groups; low-noise weights saturated; held-out metric does not test interval generalization |
| E0005 | Test cue-retrievable temporal association in a recurrent spiking network with local plasticity | Complete; supports task learning on the tested synthetic task | [Record](experiments/E0005_recurrent_temporal_association.md) | 45/45 conditions, 10k–100k neurons, 5 seeds, 2.88B neuron-steps, zero numeric failures; pair-STDP 1.00 accuracy, matching transition-frequency reference |
| E0006 | Test reward-modulated STDP with eligibility traces under delayed reward on the recurrent sequence task | Complete; preregistered accuracy thresholds supported, baseline tie | [Record](experiments/E0006_delayed_reward_eligibility.md) | 105/105 conditions; 10k/50k/100k CPU, five seeds; 1.00 eligibility accuracy through 2s; transition table also 1.00; zero numeric failures; 2.24B neuron-steps |
| E0007 | Test whether slow postsynaptic synaptic scaling reduces saturation during continued reward-eligibility learning while retaining cue recall | Complete; preregistered saturation/accuracy criteria supported; table baseline tie | [Record](experiments/E0007_homeostatic_scaling.md) | 90/90 conditions; 10k/50k/100k CPU, five seeds; >70% lower bound saturation with 1.00 accuracy; zero numeric failures; 1.92B neuron-steps |

Use stable IDs such as `E0001_runner_smoke`; never reuse an ID. Link each entry to a self-contained record under `experiments/`.
