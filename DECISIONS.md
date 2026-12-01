# Decisions

Record accepted decisions with evidence. Proposed choices below are not binding architecture decisions until reviewed and supported.

## Pending

- CI and supported CPU environments.

## Accepted

### D-001 — Standard-library runtime, TOML configs, JSON records
- Status: accepted for the experiment foundation
- Context and alternatives: infrastructure should start quickly on CPU and not force a model framework or configuration dependency. YAML and third-party schema packages were considered but would add required installs before the runner works.
- Decision: Python 3.11+; TOML via `tomllib`; JSON run records and JSONL metric events; pytest as a development extra; psutil as an optional CPU/RAM profiling extra. Current project scope is CPU-only; no GPU or model framework is installed.
- Evidence: source-tree smoke execution and eight component/integration/scale checks (recorded in E0001). This supports the runner boundary and local behavior, not comparative packaging quality.
- Trade-offs: process profiling requires the optional psutil package; clean editable install requires build tooling and network access if it is not cached.
- Date / owner: 2026-12-01 / project

### D-002 — CPU-only project execution
- Status: accepted
- Context: the available development machine has no GPU, and the project can establish its experimental foundation and advance early neural-computation research on CPU.
- Decision: target CPU execution and CPU/RAM resource measurements. GPU execution, CUDA dependencies, and hosted-GPU setup are outside the current scope.
- Evidence: user-selected project constraint; no GPU capability claim is needed for this scope.
- Trade-offs: larger workloads may be slower or memory-limited; model scaling must be sized to available CPU resources and measured incrementally.
- Date / owner: 2026-12-01 / project

### D-003 — NumPy for vectorized CPU population experiments
- Status: accepted for Milestone 2 experiments only
- Context: pure-Python per-neuron loops would make 10k–100k population sweeps needlessly slow; NumPy is already available on the development machine.
- Decision: implement candidate neuron populations with NumPy and keep it in the optional `simulation` extra, separate from the runner's base dependencies. Avoid GPU/deep-learning frameworks for these experiments.
- Evidence: 10k-unit component stress checks and the final committed 23.184B neuron-step sweep completed with zero numeric failures. The audit corrected per-neuron ISI and time-averaged quiet-fraction summaries. See [E0002](experiments/E0002_temporal_population_scale.md) and its machine-readable run record.
- Trade-offs: CPU simulation is memory efficient but vectorized array operations are not event-driven or synapse-sparse yet; the first E0002 experiment excludes connectivity.
- Date / owner: 2026-12-01 / project

## Decision record template

### D-000 — <title>
- Status: proposed / accepted / revised / retired
- Context and alternatives:
- Evidence and experiment links:
- Trade-offs and limitations:
- Date / owner:
