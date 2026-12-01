# Changelog

## Unreleased

- Added Milestone 1 TOML configuration, seeded experiment runner, JSON/JSONL records, environment capture, optional CPU/RAM profiling, CLI, and an infrastructure smoke target.
- Project scope is CPU-only; removed CUDA/PyTorch probing and GPU setup requirements.
- Verified editable pip installation with development and profiling extras; psutil-based CPU/RAM sampling is active.
- Initialized the Git repository, added version-control conventions, and pushed the baseline commit to the configured `main` remote.
- Started Milestone 2 with a researched, NumPy-vectorized CPU comparison of rate, LIF, and Izhikevich temporal responses across held-out synthetic stimulus families and populations up to 100,000.
- Added unit, CLI integration, failure-path, benchmark aggregation/failure, and scale tests; all eight passed locally. No neural model or scientific experiment was implemented.
