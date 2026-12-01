# Roadmap

Statuses: **Planning** means scoped but not implemented; **In progress** means work is underway; **Evidence complete** requires the stated exit evidence. Milestones 0–2 are evidence complete for the current CPU-first scope, and Milestone 3 is in progress. GPU execution is deferred unless measured CPU workloads require it.

## Milestone 0 — Clean research project and governance

**Status:** Evidence complete for the current CPU-first scope.
**Exit criteria:** A new contributor can set up the project, run a smoke experiment, locate the current architecture and roadmap, and understand how results are recorded.

Completed work: initialized the Git repository and Python package; documented CPU setup, data/license/privacy conventions, experiment/artifact conventions, and the mechanism decision process. The original AGI-LAB remains a read-only reference.

**Evidence:** CPU setup is documented and verified; `pip install -e ".[dev,profile]"` succeeded; the CLI smoke run and result records are present; data/privacy and version-control conventions are documented. Initial commit `3c8812c` is pushed to the supplied `main` branch. GPU/Colab is deferred under decision D-002.

## Milestone 1 — Experimental foundation

**Status:** Evidence complete for the current CPU-first scope.
**Exit criteria:** Reproducible CPU experiments with automatic records, independently testable components, and CPU/RAM resource profiling. GPU execution is deferred until measured workloads require it.

Completed: configuration validation, seed control, run metadata, structured metrics/logging, benchmark interfaces, component tests, and CPU/RAM profiling. A smoke experiment validates the runner only; it does not imply neural or language-learning capability.

**Evidence:** Eight initial automated checks passed on Windows / Python 3.13.4; later integrated suites also passed as documented in experiment records. The CLI smoke run produced a completed JSON run record and metric stream with psutil CPU/RAM sampling. Benchmark aggregation and failure-record checks passed; the scale check completed 256 records and 65,536 metric events. See `experiments/E0001_foundation_validation.md` and `REPRODUCIBILITY.md`.

## Later milestones

Milestones 4–13 remain as defined in `Agents.md`. They must not be advanced by assertion or by a narrow debugging result; each requires the charter's research workflow and exit evidence.

## Milestone 2 — Neural computation

**Status:** Evidence complete.
**GPU need:** No; both experiments ran on CPU.
**Evidence:** E0002 characterized rate, LIF, and Izhikevich candidate populations up to 100k units across eight temporal drives (288 conditions, 23.184B neuron-steps, zero numerical failures). E0003 then tested sparse recurrent E/I LIF networks through 50k cells and 1.6M directed edges (432 conditions, 8.784B neuron-steps, zero numerical failures). It demonstrated downstream signal propagation and measured activity, stability, synchrony proxy, CPU time, and RAM over multiple sizes, seeds, stimuli, coupling values, and inhibitory gains. Some strong-coupling/weak-inhibition conditions produced excessive rates above 100 Hz; this is documented as a stability-envelope limitation, not a success. See the [E0002 record](experiments/E0002_temporal_population_scale.md) and [E0003 record](experiments/E0003_sparse_ei_propagation.md).

**Evidence:** E0005 has completed the first CPU network-learning study in Milestone 3. See its outcome below. No training GPU was needed; compute will be reassessed if a measured workload requires it.

## Milestone 3 — Synaptic learning foundation

**Status:** In progress.
**Evidence to date:** E0004 completed 243 independent-synapse conditions through 100k synapses with zero numeric failures; it supports synthetic order separation but not held-out timing generalization. E0005 completed 45 recurrent-network conditions at 10k/50k/100k cells across five seeds and three rules, totaling 2.88B neuron-steps with zero numerical failures. Pair-STDP scored 1.00 successor accuracy at every scale after reverse-cycle interference, matching a transition-frequency table. E0006 completed 105 conditions at 10k/50k/100k cells across five seeds and seven method/delay conditions, totaling 2.24B neuron-steps with zero numerical failures. Reward-modulated eligibility scored 1.00 at every scale across reward delays through 2 seconds, exceeding neural controls, while the transition-frequency table also scored 1.00. Weight separation decreased with delay and short-delay weights saturated. E0007 completed 90 conditions across three scales and five seeds, totaling 1.92B neuron-steps with zero numeric failures. Slow per-neuron synaptic scaling reduced task-edge bound fractions by more than 70% while preserving 1.00 cue accuracy, but lowered immediate-reward response margin; the table reference again scored 1.00. Together these support synthetic task learning, delayed local reward credit, and control of task-specific weight saturation. They do not establish advantage over lookup, measured firing-rate homeostasis, online spike-driven plasticity, language capability, or a selected architecture.
**Next:** Run preregistered E0008 on online spike-driven plasticity at 10k/50k/100k CPU scales, with five seeds and a learned transition-table baseline. Then use the results to decide whether to refine delayed reward, adaptive thresholds, or online retention. Milestone 3 remains in progress until its mechanism, stability, retention, and baseline criteria have evidence.

## Compute need by milestone

CPU is the required and validated path. GPU/Colab will be considered only if an experiment's measured CPU runtime or memory blocks the planned work.

| Milestone | GPU needed? | CPU plan |
|---|---|---|
| 0 — Project and governance | No | CPU setup, packaging, governance, and smoke run are documented. |
| 1 — Experimental foundation | No, unless CPU limits emerge | Runner, profiling, benchmarks, tests, and infrastructure scale checks run on CPU. |
| 2 — Neural computation | No | Completed CPU population and recurrent-network tests from 1k to 100k units, reporting resource use and high-activity limits. |
| 3 — Synaptic learning | No for current work | Broad, multi-seed learning-rule experiments on CPU at 10k–100k cells; consider GPU only if measured CPU runtime or memory blocks the planned experiment. |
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
