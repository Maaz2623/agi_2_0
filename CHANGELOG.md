# Changelog

## Unreleased

- Audited E0004's actual run: pair-STDP separated the synthetic assigned order groups, but low-noise weights saturated and the scalar held-out timing metric does not demonstrate generalization. Milestone 3 is now recorded as in progress; E0005 is planned as a recurrent temporal-task study.
- Updated the project charter per user direction: CPU is the current required path, experiments should scale broadly within measured local resources, and GPU/Colab is deferred unless CPU becomes a practical blocker.
- Implemented the preregistered E0005 recurrent LIF temporal-association runner, three learning conditions, a transition-frequency reference, scale configuration, and component/run-record checks. The full 10k–100k sweep remains pending.

- Added Milestone 1 TOML configuration, seeded experiment runner, JSON/JSONL records, environment capture, optional CPU/RAM profiling, CLI, and an infrastructure smoke target.
- Historical change: project scope was temporarily narrowed to CPU-only and GPU probing was removed. The current user-approved scope is CPU-first with GPU deferred unless measured need arises; see D-002.
- Verified editable pip installation with development and profiling extras; psutil-based CPU/RAM sampling is active.
- Initialized the Git repository, added version-control conventions, and pushed the baseline commit to the configured `main` remote.
- Completed E0002, a CPU comparison of rate, LIF, and Izhikevich temporal responses across eight held-out synthetic stimulus families and populations up to 100,000: 288 conditions, 23.184B neuron-steps, and zero numerical failures. This is isolated-unit characterization, not network propagation, learning, or language generalization.
- Completed E0003, the sparse recurrent E/I CPU sweep through 50,000 neurons and 1.6 million edges: 432 conditions, 8.784B neuron-steps, and zero numerical failures. High-rate/synchronous regimes at strong coupling and weak inhibition are recorded as limitations.
- Audited the synchrony proxy for population-size comparability; the final run used normalized population-rate CV squared and a clean committed source revision. The integrated suite passes 20 tests. Milestone 2 is evidence complete; no GPU was needed.
