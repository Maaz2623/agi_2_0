# Decisions

Record accepted decisions with evidence. Proposed choices below are not binding architecture decisions until reviewed and supported.

## Pending

- CI and supported CPU environments.
- Portable GPU/Colab execution, seeding, environment capture, and profiling approach required to close Milestones 0–1.

## Accepted

### D-001 — Standard-library runtime, TOML configs, JSON records
- Status: accepted for the experiment foundation
- Context and alternatives: infrastructure should start quickly on CPU and not force a model framework or configuration dependency. YAML and third-party schema packages were considered but would add required installs before the runner works.
- Decision: Python 3.11+; TOML via `tomllib`; JSON run records and JSONL metric events; pytest as a development extra; psutil as an optional CPU/RAM profiling extra. CPU is the validated path. No GPU or model framework is installed; GPU execution remains a charter requirement, not a completed capability.
- Evidence: source-tree smoke execution and eight component/integration/scale checks (recorded in E0001). This supports the runner boundary and local behavior, not comparative packaging quality.
- Trade-offs: process profiling requires the optional psutil package; clean editable install requires build tooling and network access if it is not cached.
- Date / owner: 2026-12-01 / project

### D-002 — CPU as the validated development baseline
- Status: revised; GPU path remains open
- Context: the local development machine has no GPU, while the project charter requires a portable GPU/Colab path and GPU execution support in Milestone 1.
- Decision: keep CPU as the default and currently validated path. Do not exclude GPU support from project scope; first select and implement an optional GPU backend/runtime, then verify run records and resource measurements before marking Milestones 0–1 complete.
- Evidence: CPU experiments E0001–E0004 ran locally; no GPU experiment has been recorded.
- Trade-offs: the GPU backend adds optional dependencies and must not burden CPU setup. Until implemented, GPU capability is unavailable and larger workloads remain unassessed.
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

## Decision record template

### D-000 — <title>
- Status: proposed / accepted / revised / retired
- Context and alternatives:
- Evidence and experiment links:
- Trade-offs and limitations:
- Date / owner:
