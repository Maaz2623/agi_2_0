# Roadmap

Statuses: **Planning** means scoped but not implemented; **In progress** means work is underway; **Evidence complete** requires the stated exit evidence. Milestones 0 and 1 remain in progress because the charter-required portable GPU/Colab path and GPU execution evidence are missing. Milestone 2 is evidence complete and Milestone 3 is in progress. CPU remains the validated development path.

## Milestone 0 — Clean research project and governance

**Status:** In progress; CPU setup and governance are documented, but the charter-required portable GPU/Colab path is missing.
**Exit criteria:** A new contributor can set up the project, run a smoke experiment, locate the current architecture and roadmap, and understand how results are recorded.

Completed work: initialized the Git repository and Python package; documented CPU setup, data/license/privacy conventions, experiment/artifact conventions, and the mechanism decision process. The original AGI-LAB remains a read-only reference.

**Evidence:** CPU setup is documented and verified; `pip install -e ".[dev,profile]"` succeeded; the CLI smoke run and result records are present; data/privacy and version-control conventions are documented. The requested portable GPU/Colab setup is not yet documented. Initial commit `3c8812c` is pushed to the supplied `main` branch.

## Milestone 1 — Experimental foundation

**Status:** In progress; the CPU runner and records are verified, but GPU execution and profiling are not implemented or verified.
**Exit criteria:** Reproducible experiments with automatic records, independently testable components, and supported local and GPU execution.

Completed CPU foundation: configuration validation, seed control, run metadata, structured metrics/logging, benchmark interfaces, component tests, and CPU/RAM profiling. Remaining work: portable GPU execution, GPU-aware seeding/environment capture/resource profiling, and a verified GPU smoke run. A smoke experiment validates the runner only; it does not imply neural or language-learning capability.

**CPU evidence:** Eight initial automated checks passed on Windows / Python 3.13.4; later integrated suites also passed as documented in experiment records. The CLI smoke run produced a completed JSON run record and metric stream with psutil CPU/RAM sampling. Benchmark aggregation and failure-record checks passed; the scale check completed 256 records and 65,536 metric events. GPU support remains unverified, so Milestone 1 is not complete. See `experiments/E0001_foundation_validation.md` and `REPRODUCIBILITY.md`.

## Later milestones

Milestones 4–13 remain as defined in `Agents.md`. They must not be advanced by assertion or by a narrow debugging result; each requires the charter's research workflow and exit evidence. Do not claim Milestones 0 or 1 complete until the GPU/Colab requirement is resolved with evidence.

## Milestone 2 — Neural computation

**Status:** Evidence complete.
**GPU need:** No; both experiments ran on CPU.
**Evidence:** E0002 characterized rate, LIF, and Izhikevich candidate populations up to 100k units across eight temporal drives (288 conditions, 23.184B neuron-steps, zero numerical failures). E0003 then tested sparse recurrent E/I LIF networks through 50k cells and 1.6M directed edges (432 conditions, 8.784B neuron-steps, zero numerical failures). It demonstrated downstream signal propagation and measured activity, stability, synchrony proxy, CPU time, and RAM over multiple sizes, seeds, stimuli, coupling values, and inhibitory gains. Some strong-coupling/weak-inhibition conditions produced excessive rates above 100 Hz; this is documented as a stability-envelope limitation, not a success. See the [E0002 record](experiments/E0002_temporal_population_scale.md) and [E0003 record](experiments/E0003_sparse_ei_propagation.md).

**Next:** Continue Milestone 3 research through network-level learning, retention, stability, and fair baselines. E0004 is only a local synthetic component check; its held-out timing metric does not establish generalization. E0005 is planned to test plastic recurrent learning on a held-out temporal association task. No training GPU is needed for the initial experiments; compute will be reassessed if measured workload requires it.

## Milestone 3 — Synaptic learning foundation

**Status:** In progress.
**Evidence to date:** E0004 completed 243 independent-synapse conditions through 100k synapses with zero numeric failures. Pair-STDP separated assigned synthetic order groups, but weights saturated at low noise and the held-out timing score is not a valid generalization test. The symmetric Hebbian and no-learning controls remained near chance. E0004 does not meet Milestone 3 exit criteria because no recurrent task, retention, or stability under learning has been demonstrated.
**Next:** Preregister E0005 before implementation: a recurrent temporal association task with held-out sequence/timing combinations, pair STDP and matched no-learning/order-insensitive controls, saturation and activity measures, retention/interference, and compute cost. Advance only when network learning, stability, and retention have evidence.

## Compute need by milestone

CPU is the default validated path. GPU/Colab support is required for the experimental foundation but remains unimplemented; later compute needs will be assessed from measured runtime, memory, and workload rather than assumed.

| Milestone | GPU needed? | CPU plan |
|---|---|---|
| 0 — Project and governance | GPU/Colab path must be documented | CPU setup is verified; document the portable hosted-GPU setup. |
| 1 — Experimental foundation | Yes: smoke execution and profiling support | CPU runner is verified; add and validate optional GPU execution, metadata, seeding, and resource capture. |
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
