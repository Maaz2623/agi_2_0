# Known limitations

- E0002/E0003 use synthetic drives and simplified rate, LIF, and Izhikevich units; E0003's sparse recurrent network is LIF only. No synaptic learning mechanism or training dataset has been evaluated yet.
- The 100M parameter target is aspirational and has no demonstrated feasibility or capability claim.
- The benchmark harness is task-agnostic infrastructure and has only synthetic unit fixtures; no scientific benchmark protocol or dataset is selected.
- E0003's strongest coupling with weak inhibition produces very high population rates (up to 286 Hz downstream mean in a condition) and high synchrony; a useful operating region has not been established for learning.
- Network topology is random and unstructured, synapses have fixed weights and no transmission delay, and stimuli are synthetic. These experiments do not test language or LLM-like generalization.
- Scientific benchmarks and datasets are still unselected; the benchmark harness has only synthetic test fixtures.
- Data sources, licenses, partitions, and contamination checks have not been selected.
- E0004's synthetic independent-synapse result is not network task learning. Its low-noise weights saturate, and the scalar held-out timing metric does not establish generalization to unseen intervals.
- E0005 tests only a seeded four-event cycle with fixed random topology and one reversed-cycle interference exposure. A simple transition-frequency table matched pair-STDP's perfect accuracy; this experiment does not show better data or compute efficiency, broad sequence generalization, or language capability.
- E0006 tests a seeded four-event cycle with explicit balanced reward labels and only five confirmatory seeds. A transition-frequency table again achieved perfect accuracy. Eligibility maintained ceiling accuracy while response margin and learned weight separation fell with reward delay; short-delay weights saturated at both bounds. It does not establish general reinforcement learning, reward prediction, or language generalization.
- E0005/E0006 training applies plasticity updates from scripted event-order exposures; network activity is simulated for cue recall, but training does not yet generate the event timings through online spiking dynamics. This isolates the synaptic update rule and delays, but omits interactions between plasticity and training-time network activity.
- E0007's slow scaling rule reduced saturation on task-specific event edges while maintaining perfect accuracy, but it normalizes synaptic sums rather than targeting measured firing rates. The deterministic transition-table baseline remained perfect, the immediate-reward response margin decreased, and no broad sequence generalization was tested.
