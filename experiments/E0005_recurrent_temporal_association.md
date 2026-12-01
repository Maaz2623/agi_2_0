# Experiment E0005: Recurrent temporal association with local plasticity

## Status and metadata
- Status: complete; preregistered CPU scale sweep executed
- Date: 2026-12-01
- Code revision: `cb94813cdfbac3df532453056b9e71c2697e24ff`
- Owner: AGI-LAB 2.0

## Research question and prior work

**Question:** In a large-scale recurrent spiking network, does local pair-STDP learn directed event transitions that can be retrieved from a cue, and how do stability and interference compare with order-insensitive and no-learning controls?

Bi and Poo (1998) measured asymmetric timing-dependent LTP/LTD in cultured hippocampal neurons and found dependence on initial synaptic strength and postsynaptic cell type. This supports testing a bounded timing-dependent rule while treating its exponential window as a candidate, not a universal biological law. [Primary study](https://www.gatsby.ucl.ac.uk/~pel/course_wuhan/papers/bi.poo_1998.pdf)

Song, Miller, and Abbott (2000) modeled pair STDP with competition and synaptic balance. This motivates a network-level comparison beyond independent synapses. E0003 also found excessive activity under strong coupling with weak inhibition, so stability must be measured alongside retrieval. [Primary study](https://www.nature.com/articles/nn0900_919)

Vogels et al. (2011) modeled inhibitory plasticity as a homeostatic mechanism for balancing network activity and supporting synaptic memories. It motivates measuring activity and deferring inhibitory plasticity until the core comparison is interpretable. [Primary study](https://pubmed.ncbi.nlm.nih.gov/22075724/)

**Known:** E0004's update separated assigned synthetic order groups in isolated synapses, but saturated at low noise and did not validly test held-out timing. E0003 supplies a fixed sparse E/I propagation baseline, not a learning baseline. **Uncertain:** Whether local timing updates in a recurrent network create cue-retrievable directed transitions, whether learned direction survives competing reversed sequences, and whether activity stays in a useful range. **Hypothesis:** With four event populations arranged in a seed-randomized directed cycle, pair-STDP will achieve at least 0.50 mean successor accuracy after training (chance is 0.25), exceed both controls by at least 0.15 accuracy points across five seeds, and retain at least 0.40 accuracy for the original cycle after reversed-cycle interference. Thresholds are fixed before implementation and will not be revised after evaluation.

## Method

- **Task:** Four event populations are assigned a directed cycle by a seeded random permutation. Each training episode presents one population's spike event followed by its successor's event, at lags cycling through 5, 15, and 25 ms. At recall, stimulate one population alone and classify its successor by which of the other three event populations produces the most downstream spikes. The transition cycle is randomized per seed and is not encoded in inference logic.
- **Network:** Sparse recurrent 80/20 E/I LIF network based on E0003. Sizes: 10k, 50k, and 100k cells; 32 outgoing edges per neuron. Four disjoint event populations each contain 5% of excitatory cells. Topology and event populations are identical across matched rule conditions. Only recurrent excitatory event-to-event weights change; background weights remain fixed. Plastic bounds are [0.05, 0.70], starting weight 0.35.
- **Mechanisms:** Pair-STDP update `Δw = ±η exp(-|Δt|/τ)` with potentiation for pre-before-post and depression for post-before-pre; symmetric Hebbian control increments both edge directions for a coactive pair regardless of event order; and fixed-weight/no-learning control. Set η=0.01 and τ=20 ms. Same seeded graph, event episodes, initial weights, and training count within each matched condition.
- **Training and evaluation:** Train each of four cycle transitions 50 times (200 paired episodes) using event timing only. At recall, stimulate one event group for 40 ms, then measure successor spikes in the following 60 ms without plastic updates. Present the exact reverse cycle 20 times as interference and evaluate original and reverse cycles separately. Confirmatory seeds: 101, 211, 307, 401, 503. A separate 1k-cell engineering smoke with reduced training repetitions and a 6 ms cue yielded chance-level predictions; the cue was extended to 40 ms for a development pilot on seed 11. Seed 11 is excluded from confirmatory results. Cross three sizes and three mechanisms for 45 primary conditions. A non-biological transition-frequency table trained on the same episodes is a data-matched reference.
- **Primary outcomes:** successor accuracy (chance 0.25), response margin, original and reverse cycle accuracy before and after interference, retention ratio, plastic-weight bound fractions, excitatory/inhibitory rates, recruitment, 10 ms population-rate CV², numerical failures, wall time, neuron-steps/second, peak process RSS, and per-seed/per-size results.
- **Ablations:** no-plasticity and symmetric-Hebbian controls are mandatory. Inhibitory plasticity and homeostasis are deferred until the core comparison is stable and interpretable.
- **Scale protocol:** 10k, 50k, and 100k neurons with 32 edges/cell and five seeds. If resource use makes the full grid impractical, complete matched rules and seeds at smaller sizes first, report exclusions, and do not describe an incomplete sweep as complete.
- **Decision rule:** pair-STDP supports the hypothesis only if mean successor accuracy is ≥0.50 and at least 0.15 above each plasticity control across five seeds at a scale, with original-cycle accuracy ≥0.40 after reversed-cycle interference. The transition-frequency reference is expected to provide an upper bound for this deterministic task. Report seed-level results and all slices, including null and negative outcomes. Do not claim language generalization from this synthetic task.

## Reproduction

- Exact command: `agi-lab run configs/plasticity_recurrent_association.toml`
- Configuration: `configs/plasticity_recurrent_association.toml`; values are frozen in the committed config.
- Tests: `python -m pytest -q` — 31 passed in 14.36 seconds. New checks cover timing sign, symmetric/no-learning controls, deterministic task/seed generation, bounds, numeric stability, and run-record integration.
- Engineering smoke: `agi-lab run configs/plasticity_recurrent_association_smoke.toml` completed three 1k-cell rule conditions with zero numeric failures and wrote 63 metric events. Artifact: `runs/E0005_recurrent_temporal_association_smoke-20261201T081710-f40cb5e5/`. This is runner/component verification only; it is not included in the confirmatory results.
- Data: generated synthetic event episodes; no external data/license applies. Record generator version, seeds, cycle mappings, and configuration in each run.
- Environment: CPU only; record local CPU/RAM and runtime. GPU is deferred unless the measured run exceeds practical CPU resource limits.

## Results

Confirmatory run: `runs/E0005_recurrent_temporal_association-20261201T081832-057713fa/`.

| Measure | Result |
|---|---:|
| Conditions | 45 / 45 complete (3 sizes × 3 rules × 5 seeds) |
| Metric events | 945 |
| Total neuron-steps | 2,880,000,000 |
| Numeric failures | 0 |
| Wall time | 172.44 s |
| Peak process RSS | 46,096,384 bytes |
| Peak sampled CPU | 12.64% of total host capacity |
| Mean edges / condition | 1,706,667 |
| Metrics SHA-256 | `734d36ef0f72ac7e71abef0ab8dfc6eec0c83fc125b11d3f4a93ebfdea19766f` |

Environment: Windows 11, Python 3.13.4, NumPy 2.3.0, psutil 7.2.2, pytest 8.4.2; Intel CPU, 8 logical CPUs, 16.95 GB RAM, 3.89 GB available at run start. The run record captures commit `cb94813cdfbac3df532453056b9e71c2697e24ff` with a clean tree.

| Network size | Rule | Training accuracy | Original after interference | Reverse after interference | Mean elapsed / condition |
|---:|---|---:|---:|---:|---:|
| 10k | Pair STDP | 1.00 | 1.00 | 0.00 | 0.65 s |
| 10k | Symmetric Hebbian | 0.30 | 0.55 | 0.45 | 0.76 s |
| 10k | No learning | 0.40 | 0.40 | 0.30 | 0.50 s |
| 50k | Pair STDP | 1.00 | 1.00 | 0.00 | 3.62 s |
| 50k | Symmetric Hebbian | 0.55 | 0.30 | 0.70 | 3.78 s |
| 50k | No learning | 0.30 | 0.30 | 0.45 | 2.86 s |
| 100k | Pair STDP | 1.00 | 1.00 | 0.00 | 7.83 s |
| 100k | Symmetric Hebbian | 0.65 | 0.65 | 0.35 | 7.95 s |
| 100k | No learning | 0.40 | 0.40 | 0.20 | 6.44 s |

Pair-STDP accuracy was 1.00 for every one of the five confirmatory seeds at all three sizes. It exceeded the symmetric Hebbian control by 0.70, 0.45, and 0.35 mean accuracy points at 10k, 50k, and 100k, and exceeded no-learning by 0.60, 0.70, and 0.60. It retained 1.00 original-cycle accuracy after the 20-repeat reverse-cycle interference at each size. The simple transition-frequency table scored 1.00 throughout, matching pair-STDP on this task.

Across recall conditions, pair-STDP mean excitatory rates were 4.45, 4.46, and 4.46 Hz at 10k, 50k, and 100k; inhibitory rates were 0.40, 0.41, and 0.40 Hz. No state or weight non-finite failures occurred. Pair-STDP plastic weights did not reach either bound. Symmetric Hebbian weights reached the upper bound on about half of event-to-event contacts. No-learning weights remained unchanged.

The small smoke run and the separate cue-duration engineering pilot are described above; neither is included in the confirmatory statistics.

## Limitations and next decision

The preregistered accuracy and interference thresholds were met at all three network sizes. This is evidence that the implemented pair-STDP update can shape cue-retrievable directed transitions in this synthetic recurrent network and remain stable under the tested activity regime. The result is bounded: the transition-frequency table also achieved 1.00 accuracy at much lower complexity, so the experiment does not establish an advantage in data efficiency, compute efficiency, or generality. The no-learning control was variable across seeds, and symmetric Hebbian sometimes reached moderate accuracy, which shows that random topology and task setup contribute to performance.

This is a synthetic sequence-memory experiment, not language learning or evidence of semantic memory. It uses four event populations, one cycle per seed, selected LIF/STDP parameters, and a fixed random topology. The interference test uses one reversed-cycle exposure budget and does not test long-term consolidation. E0004 remains unchanged and does not count as E0005 evidence.

Keep Milestone 3 in progress. Next compare another plasticity family, such as reward-modulated STDP with eligibility traces, and measure homeostatic stabilization/retention under matched network and data budgets. Do not advance to language modeling until the broader mechanism comparisons and milestone exit criteria have evidence.
