# Roadmap

Statuses: **Planning** means scoped but not implemented; **In progress** means work is underway; **Evidence complete** requires the stated exit evidence. Milestones 0–3 are evidence complete for the current CPU-first research foundation; Milestone 4 is in progress. GPU execution is deferred unless measured CPU workloads require it.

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

Milestones 5–13 remain as defined in `Agents.md`. They must not be advanced by assertion or by a narrow debugging result; each requires the charter's research workflow and exit evidence.

## Milestone 2 — Neural computation

**Status:** Evidence complete.
**GPU need:** No; both experiments ran on CPU.
**Evidence:** E0002 characterized rate, LIF, and Izhikevich candidate populations up to 100k units across eight temporal drives (288 conditions, 23.184B neuron-steps, zero numerical failures). E0003 then tested sparse recurrent E/I LIF networks through 50k cells and 1.6M directed edges (432 conditions, 8.784B neuron-steps, zero numerical failures). It demonstrated downstream signal propagation and measured activity, stability, synchrony proxy, CPU time, and RAM over multiple sizes, seeds, stimuli, coupling values, and inhibitory gains. Some strong-coupling/weak-inhibition conditions produced excessive rates above 100 Hz; this is documented as a stability-envelope limitation, not a success. See the [E0002 record](experiments/E0002_temporal_population_scale.md) and [E0003 record](experiments/E0003_sparse_ei_propagation.md).

**Evidence:** E0005–E0008 completed large CPU network-learning studies in Milestone 3. No training GPU was needed; compute will be reassessed if a measured workload requires it.

## Milestone 3 — Synaptic learning foundation

**Status:** Evidence complete for the tested synaptic-learning foundation; individual mechanisms remain open for refinement and broader tasks.
**Cumulative evidence:** E0004 measured STDP order separation through 100k synapses, with saturation and an inconclusive held-out timing metric. E0005 showed pair-STDP cue retrieval after reverse-cycle interference at 10k/50k/100k, matching a transition-frequency table. E0006 showed reward eligibility learning its scripted task through 2-second delays, also tying that table; trace separation fell with delay and short-delay weights saturated. E0007's interaction of eligibility and slow synaptic scaling reduced combined task-edge bound fractions by over 70% while preserving cue recall, with lower immediate-reward response margin. See the linked records for protocols and exact costs.
E0008 completed the preregistered 105-condition online-spiking sweep over 10k/50k/100k cells and five seeds (51.6096B neuron-steps; 3,700.90 s wall time; 48.35 MB peak RSS; zero numerical failures). Pair-STDP improved held-out accuracy over the untrained control by 0.620–0.712 but remained below the data-matched transition-frequency learner (0.725–0.775 vs 0.814). Reward eligibility stayed near chance and is a negative result. Synaptic scaling reduced combined bound fraction by about 65%; adaptive thresholds lowered excitatory rate from about 14.7 Hz to 5.25 Hz, with accuracy cost at 10k and acceptable preregistered loss at 50k/100k. E0005 measured retention after reverse-cycle interference; E0007 measured cue retention under continued learning and scaling. Across E0004–E0008, the program has measured STDP/LTP-LTD, Hebbian and reward-modulated updates, eligibility/three-factor learning, synaptic scaling/competition, threshold adaptation, interactions, stability, retention, and a simple non-neural data-matched baseline. These meet Milestone 3's foundation exit criteria for the defined synthetic tasks.

**Scope boundary:** Evidence completion does not mean every mechanism is optimized or validated beyond the tested settings. The frequency-table baseline remains stronger than the online neural learner; delayed reward eligibility failed on E0008; E0008 itself did not measure post-training retention; and no language capability has been demonstrated. Continue these as open research questions under later milestones. E0008's 128 training examples per seed are enough for this mechanism comparison, not a broad generalization claim. See the per-seed methods and limitations in the linked experiment records.

## Milestone 4 — Credit assignment and delayed learning

**Status:** In progress; E0009 confirmatory execution and preregistered analysis complete. Context-RPE retained modest above-no-learning accuracy through 1 s, but hypotheses H1, H3, and H4 were not supported; only the delay-retention tolerance H2 was supported. E0010 and broader efficiency/scaling comparisons remain outstanding.
**Exit criteria:** The system learns from delayed outcomes on controlled tasks, and credit-assignment efficiency, stability, and scaling behavior are compared across methods.
**First study:** E0009 completed its 210-condition confirmation over 10k/50k/100k populations and five reserved seeds (167.1168B neuron-steps, 10,430.21 s, 46.15 MiB peak RSS, zero condition or finite-state failures). At 1 s context-RPE accuracy was 0.322/0.317/0.320 across sizes; raw eligibility was 0.323/0.319/0.322, while REINFORCE and the table scored 0.950–1.000. H2 (≤0.10 loss from zero to 1 s) was supported at all sizes. H1, H3, and H4 were not supported. There was no monotonic accuracy increase with population size. This supports modest delayed learning on this controlled task, not a context-RPE advantage. E0009 allows only one pending outcome, so it does not test overlapping reward queues.

**Complementary study:** E0010 is drafted to test fixed random feedback, global reward-time error, local event eligibility, and a hybrid method on a random nonlinear prediction task with overlapping outcomes. It will compare 10k–100k hidden populations against exact-feedback learning. Implementation and results are pending.

## Compute need by milestone

CPU is the required and validated path. GPU/Colab will be considered only if an experiment's measured CPU runtime or memory blocks the planned work.

| Milestone | GPU needed? | CPU plan |
|---|---|---|
| 0 — Project and governance | No | CPU setup, packaging, governance, and smoke run are documented. |
| 1 — Experimental foundation | No, unless CPU limits emerge | Runner, profiling, benchmarks, tests, and infrastructure scale checks run on CPU. |
| 2 — Neural computation | No | Completed CPU population and recurrent-network tests from 1k to 100k units, reporting resource use and high-activity limits. |
| 3 — Synaptic learning | No for current work | Broad, multi-seed learning-rule experiments on CPU at 10k–100k cells; consider GPU only if measured CPU runtime or memory blocks the planned experiment. |
| 4 — Credit assignment | No for current work | E0009's 10k–100k confirmation is complete. For new exploratory population-scaling comparisons, use 10k/15k/20k by default; preserve already preregistered protocols and use larger scales when the research question requires them. |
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
