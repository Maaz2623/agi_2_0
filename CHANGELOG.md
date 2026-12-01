# Changelog

## Unreleased

- Audited E0004's actual run: pair-STDP separated the synthetic assigned order groups, but low-noise weights saturated and the scalar held-out timing metric does not demonstrate generalization.
- Updated the project charter per user direction: CPU is the current required path, experiments should scale broadly within measured local resources, and GPU/Colab is deferred unless CPU becomes a practical blocker. The charter continuation now points to broader Milestone 3 mechanism comparisons.
- Implemented and completed E0005: 45 recurrent LIF conditions across 10k–100k cells, five seeds, and three mechanisms; pair-STDP reached 1.00 successor accuracy at all sizes and after reverse-cycle interference, matching the transition-frequency baseline. 2.88B neuron-steps, zero numeric failures, 172.44 s, 46.1 MB peak RSS.
- Preregistered E0006, a 105-condition CPU comparison of reward-modulated STDP with one-second eligibility traces under 0–2 second reward delays, against E0005 learning controls.
- Implemented and completed E0006: eligibility achieved 1.00 cue-successor accuracy across 10k/50k/100k cells and 0–2s delays; the transition-frequency reference also scored 1.00. Weight separation declined with delay and short-delay weights saturated. 2.24B neuron-steps, zero numeric failures, 317.04 s, 47.7 MB peak RSS. Full result and limits in the experiment record.
- Researched and preregistered E0007: compare slow postsynaptic scaling with eligibility-only learning at 10k/50k/100k CPU scales, five new seeds, three reward delays, and doubled exposure to measure saturation/recall trade-offs.
- Implemented and completed E0007: slow task-edge synaptic scaling reduced combined bound fractions from ~0.50 to ~0.14 while retaining 1.00 cue accuracy; table baseline still tied, and immediate-reward margins fell. 1.92B neuron-steps, zero numeric failures, 475.58 s, 47.4 MB peak RSS.
- Researched and preregistered E0008, a 105-condition online spike-driven comparison across 10k–100k CPU networks, with random seed-specific transition data, five new seeds, delayed reward, threshold/scaling ablations, and a matched data learner. A separate 10k development pilot is labeled non-confirmatory.

- Added Milestone 1 TOML configuration, seeded experiment runner, JSON/JSONL records, environment capture, optional CPU/RAM profiling, CLI, and an infrastructure smoke target.
- Historical change: project scope was temporarily narrowed to CPU-only and GPU probing was removed. The current user-approved scope is CPU-first with GPU deferred unless measured need arises; see D-002.
- Verified editable pip installation with development and profiling extras; psutil-based CPU/RAM sampling is active.
- Initialized the Git repository, added version-control conventions, and pushed the baseline commit to the configured `main` remote.
- Completed E0002, a CPU comparison of rate, LIF, and Izhikevich temporal responses across eight held-out synthetic stimulus families and populations up to 100,000: 288 conditions, 23.184B neuron-steps, and zero numerical failures. This is isolated-unit characterization, not network propagation, learning, or language generalization.
- Completed E0003, the sparse recurrent E/I CPU sweep through 50,000 neurons and 1.6 million edges: 432 conditions, 8.784B neuron-steps, and zero numerical failures. High-rate/synchronous regimes at strong coupling and weak inhibition are recorded as limitations.
- Audited the synchrony proxy for population-size comparability; the final run used normalized population-rate CV squared and a clean committed source revision. The integrated suite passes 20 tests. Milestone 2 is evidence complete; no GPU was needed.
