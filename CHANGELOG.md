# Changelog

## Unreleased

- Added Milestone 1 TOML configuration, seeded experiment runner, JSON/JSONL records, environment capture, optional CPU/RAM profiling, CLI, and an infrastructure smoke target.
- Project scope is CPU-only; removed CUDA/PyTorch probing and GPU setup requirements.
- Verified editable pip installation with development and profiling extras; psutil-based CPU/RAM sampling is active.
- Initialized the Git repository, added version-control conventions, and pushed the baseline commit to the configured `main` remote.
- Completed E0002, a CPU comparison of rate, LIF, and Izhikevich temporal responses across eight held-out synthetic stimulus families and populations up to 100,000: 288 conditions, 23.184B neuron-steps, and zero numerical failures. This is isolated-unit characterization, not network propagation, learning, or language generalization.
- Completed E0003, the sparse recurrent E/I CPU sweep through 50,000 neurons and 1.6 million edges: 432 conditions, 8.784B neuron-steps, and zero numerical failures. High-rate/synchronous regimes at strong coupling and weak inhibition are recorded as limitations.
- Audited the synchrony proxy for population-size comparability; the final run used normalized population-rate CV squared and a clean committed source revision. The integrated suite passes 20 tests. Milestone 2 is evidence complete; no GPU was needed.
