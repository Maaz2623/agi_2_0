# Roadmap

Statuses: **Planning** means scoped but not implemented; **In progress** means work is underway; **Evidence complete** requires the stated exit evidence. Milestones 1 and 2 are evidence complete for CPU development. GPU needs are assessed per milestone below; Colab is the planned option if a later training workload demonstrates a need.

## Milestone 0 — Clean research project and governance

**Status:** Evidence complete.  
**Exit criteria:** A new contributor can set up the project, run a smoke experiment, locate the current architecture and roadmap, and understand how results are recorded.

Completed work: initialized the Git repository and Python package; documented CPU setup, data/license/privacy conventions, experiment/artifact conventions, and the mechanism decision process. The original AGI-LAB remains a read-only reference.

**Evidence:** CPU setup is documented and verified; `pip install -e ".[dev,profile]"` succeeded; the CLI smoke run and result records are present; data/privacy and version-control conventions are documented. Initial commit `3c8812c` is pushed to the supplied `main` branch, and the working tree is clean.

## Milestone 1 — Experimental foundation

**Status:** Evidence complete.  
**Exit criteria:** Reproducible experiments with automatic records, independently testable components, and supported CPU execution.

Planned work: configuration validation, seed control, run metadata, structured metrics/logging, benchmark interfaces, component tests, and CPU/RAM profiling. GPU execution is outside the current project scope. A smoke experiment validates the runner only; it does not imply neural or language-learning capability.

**Evidence:** Eight automated checks pass on Windows / Python 3.13.4 after package installation. The integrated CLI smoke run produced a completed JSON run record and metric stream with psutil CPU/RAM sampling active. The generic benchmark aggregation and failure-record checks passed. The scale check completed 256 independent run records and 65,536 metric events. See `experiments/E0001_foundation_validation.md`.

## Later milestones

Milestones 3–13 remain as defined in `Agents.md`. They must not be advanced by assertion or by a narrow debugging result; each requires the charter's research workflow and exit evidence.

## Milestone 2 — Neural computation

**Status:** Evidence complete.
**GPU need:** No; both experiments ran on CPU.
**Evidence:** E0002 characterized rate, LIF, and Izhikevich candidate populations up to 100k units across eight temporal drives (288 conditions, 23.184B neuron-steps, zero numerical failures). E0003 then tested sparse recurrent E/I LIF networks through 50k cells and 1.6M directed edges (432 conditions, 8.784B neuron-steps, zero numerical failures). It demonstrated downstream signal propagation and measured activity, stability, synchrony proxy, CPU time, and RAM over multiple sizes, seeds, stimuli, coupling values, and inhibitory gains. Some strong-coupling/weak-inhibition conditions produced excessive rates above 100 Hz; this is documented as a stability-envelope limitation, not a success. See the [E0002 record](experiments/E0002_temporal_population_scale.md) and [E0003 record](experiments/E0003_sparse_ei_propagation.md).

**Next:** Milestone 3 begins with research on STDP and related local plasticity rules, followed by controlled CPU experiments and suitable baselines. No training GPU is needed for the initial experiments; compute will be reassessed if their measured workload requires it.

## Compute need by milestone

The active plan is CPU-only. These are workload expectations, not claims that every planned experiment will fit a particular runtime. We will measure elapsed time and memory and revisit compute only when an actual experiment exceeds the local budget.

| Milestone | GPU needed? | CPU plan |
|---|---|---|
| 0 — Project and governance | No | Setup, documentation, and smoke run on the workstation. |
| 1 — Experimental foundation | No | Runner, profiling, benchmarks, and large infrastructure tests run on CPU. |
| 2 — Neural computation | No | Completed CPU population and recurrent-network tests from 1k to 100k units, reporting resource use and high-activity limits. |
| 3 — Synaptic learning | No for initial work | Controlled learning-rule experiments on CPU; prioritize interpretable comparisons over large simulation size. |
| 4 — Credit assignment | No for initial work | Small delayed-learning tasks on CPU. |
| 5 — Representations | No for initial work | CPU-controlled representation tests and ablations. |
| 6 — Temporal processing | No for initial work | CPU sequence and context experiments at measured sizes. |
| 7 — Memory and consolidation | No for initial work | CPU retrieval, retention, and interference experiments. |
| 8 — Concept formation | No for initial work | CPU experiments on structured, held-out examples. |
| 9 — Causal and predictive learning | No for initial work | CPU controlled environments and intervention tests. |
| 10 — Language data and input pipeline | No | CPU data validation, deduplication, manifests, and token counts. |
| 11 — Native language modeling | Tiny pilots: no; useful scale: likely | Start with small CPU pilots. If measured training time or memory blocks the planned scale, move training runs to Colab as agreed. |
| 12 — Generation and continual learning | Tiny models: no; larger evaluations: likely | Develop and debug on CPU; use Colab when the model size or evaluation volume exceeds local limits. |
| 13 — Integrated architecture and scaling | Likely for practical scaling | Keep CPU tests for components and small comparisons; use Colab for larger scaling steps if pilots justify them. |

We will make a fresh compute recommendation at each milestone using actual parameter count, data volume, runtime, peak RAM, and experiment budget. Colab is not required before that evidence.
