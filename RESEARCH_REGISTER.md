# Research register

| ID | Open problem | Evidence needed | Planned next step | Status |
|---|---|---|---|---|
| R-001 | Reproducible, low-friction experiment records for CPU research | CPU smoke-run, environment capture, metrics, and CPU/RAM profiling demonstrated | Reassess GPU/Colab only if a measured CPU workload exceeds practical runtime or memory limits | Closed for current CPU-first scope |
| R-002 | Which recurrent neural computation family offers useful temporal processing per unit cost and stable activity? | E0002 compared candidate isolated units; E0003 mapped sparse LIF E/I propagation through 50k cells. Other recurrent models and learned dynamics remain untested. | Compare alternatives when a task requires them; do not infer architecture superiority from propagation alone | Partially answered |
| R-003 | Can local plasticity support stable task learning with useful retention? | E0004 is an independent-synapse check; network task learning, stability under learning, and retention remain untested | Run large-scale CPU E0005 with sequence association, controls, interference, and resource measures | Open |
| R-004 | Does pair STDP retain useful order separation without weight saturation, and generalize across actual held-out lag probes? | E0004 weights saturate at low noise and its scalar held-out metric does not evaluate each held-out lag | Treat E0004 as preliminary component evidence; use a new experiment ID if directly retesting this question | Open |
