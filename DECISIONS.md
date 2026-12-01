# Decisions

Record accepted decisions with evidence. Proposed choices below are not binding architecture decisions until reviewed and supported.

## Pending

- CI and supported CPU environments.
- Reassess GPU/Colab execution only if measured CPU runtime or memory becomes a practical blocker.

## Accepted

### D-001 — Standard-library runtime, TOML configs, JSON records
- Status: accepted for the experiment foundation
- Context and alternatives: infrastructure should start quickly on CPU and not force a model framework or configuration dependency. YAML and third-party schema packages were considered but would add required installs before the runner works.
- Decision: Python 3.11+; TOML via `tomllib`; JSON run records and JSONL metric events; pytest as a development extra; psutil as an optional CPU/RAM profiling extra. CPU is the required validated path. No GPU or model framework is installed; GPU is deferred unless measured CPU resource limits require it.
- Evidence: source-tree smoke execution and eight component/integration/scale checks (recorded in E0001). This supports the runner boundary and local behavior, not comparative packaging quality.
- Trade-offs: process profiling requires the optional psutil package; clean editable install requires build tooling and network access if it is not cached.
- Date / owner: 2026-12-01 / project

### D-002 — CPU-first execution; GPU only when measured need warrants it
- Status: accepted per user direction
- Context: the project can advance its research foundation with CPU experiments; longer runtimes are acceptable while CPU memory and runtime remain workable.
- Decision: keep CPU as the required and validated execution path. Run broad, multi-seed, large-scale experiments up to measured local resource limits. Add GPU/Colab only if an actual workload exceeds an agreed practical runtime or memory budget.
- Evidence: E0002 completed 23.184B neuron-steps; E0003 completed 8.784B neuron-steps through 50k recurrent cells; E0004 completed 1.798B synapse presentations. These establish useful CPU capacity, not a universal scaling ceiling.
- Trade-offs: larger sweeps may take longer; each experiment must report actual runtime and memory so future compute choices use evidence.
- Date / owner: 2026-12-01 / project

### D-003 — NumPy for vectorized CPU population experiments
- Status: accepted for Milestone 2 experiments only
- Context: pure-Python per-neuron loops would make 10k–100k population sweeps needlessly slow; NumPy is already available on the development machine.
- Decision: implement candidate neuron populations with NumPy and keep it in the optional `simulation` extra, separate from the runner's base dependencies. Avoid GPU/deep-learning frameworks for these experiments.
- Evidence: 10k-unit component stress checks; E0002's final committed 23.184B neuron-step isolated-population sweep; and E0003's 8.784B neuron-step sparse recurrent network sweep through 50k units all completed with zero numeric failures. See [E0002](experiments/E0002_temporal_population_scale.md), [E0003](experiments/E0003_sparse_ei_propagation.md), and their machine-readable records.
- Trade-offs: NumPy vectorization makes independent populations efficient; sparse recurrent delivery still incurs event-update cost and its random graph has no learned structure. These are experiment implementations, not the selected final architecture.
- Date / owner: 2026-12-01 / project

### D-004 — Keep recurrent E/I balance as an experimental variable
- Status: accepted for experiment design; no fixed network architecture selected
- Context: a single excitatory/inhibitory setting would conceal strong activity-regime changes and could mistake excessive synchronous firing for useful propagation.
- Decision: compare explicit coupling and inhibition conditions against a disconnected control; do not adopt E0003's weights as project defaults.
- Evidence: E0003 found reproducible propagation at moderate coupling, while strong coupling with weak inhibition produced mean downstream rates up to 286 Hz. See [E0003](experiments/E0003_sparse_ei_propagation.md).
- Trade-offs: crossing conditions increases runtime; a random unstructured fixed-outdegree graph remains a simplified test topology.
- Date / owner: 2026-12-01 / project

### D-005 — Use 10k/15k/20k as the default exploratory scale sweep
- Status: accepted per user direction; applies to new exploratory population-scaling comparisons
- Context and alternatives: E0009 spent 2 h 54 m on 10k/50k/100k populations, yet found no monotonic accuracy benefit across those sizes. Repeating large gaps by default is expensive and gives limited resolution near the low end. A 10k/15k/20k sweep can resolve whether modest capacity increases help while keeping CPU time manageable.
- Decision: for new exploratory scale sweeps, hold task, experience budget, seeds, methods, and evaluation fixed while comparing 10k, 15k, and 20k populations. Treat this as the working default, not as a replacement for already preregistered protocols or for later experiments whose explicit question requires larger-scale evidence. Report per-size runtime and uncertainty; do not infer general scaling from three nearby sizes.
- Evidence and limitations: E0009's context-RPE held-out accuracy was 0.383/0.373/0.391 at zero delay and 0.322/0.317/0.320 at 1 s for 10k/50k/100k. This showed no upward trend over that interval, but does not predict the 10k–20k trend or other tasks.
- Date / owner: 2026-12-01 / project

## Decision record template

### D-000 — <title>
- Status: proposed / accepted / revised / retired
- Context and alternatives:
- Evidence and experiment links:
- Trade-offs and limitations:
- Date / owner:
