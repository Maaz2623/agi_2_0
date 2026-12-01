# Changelog

## Unreleased

- Added Milestone 1 TOML configuration, seeded experiment runner, JSON/JSONL records, environment capture, optional CPU/RAM profiling, CLI, and an infrastructure smoke target.
- Project scope is CPU-only; removed CUDA/PyTorch probing and GPU setup requirements.
- Verified editable pip installation with development and profiling extras; psutil-based CPU/RAM sampling is active.
- Initialized the Git repository, added version-control conventions, and pushed the baseline commit to the configured `main` remote.
- Completed E0002, a CPU comparison of rate, LIF, and Izhikevich temporal responses across eight held-out synthetic stimulus families and populations up to 100,000: 288 conditions, 23.184B neuron-steps, and zero numerical failures. This is isolated-unit characterization, not network propagation, learning, or language generalization.
- Corrected and audited quiet-fraction and per-neuron ISI summaries; the integrated 15-test suite passed before the final recorded sweep. E0003 will investigate sparse recurrent E/I propagation.
