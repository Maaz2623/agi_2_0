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
