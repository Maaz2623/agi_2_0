# Experiment E0004: Pair-based STDP and temporal order

## Status and metadata
- Status: complete; outcome supports synthetic order separation, while the preregistered held-out timing claim is inconclusive because its probe metric does not depend on the tested interval in a meaningful way.
- Date: 2026-12-01
- Code revision: `ed282957b05e03f98ba52bff43fcc7a90c152ab8`
- Owner: AGI-LAB 2.0

## Scientific question and prior work

**Question:** Can a local pair-based STDP rule store the temporal order of correlated pre/post spikes more reliably than an order-insensitive rate-Hebbian rule or no plasticity, and does the effect persist under jitter and corrupted pairings?

Bi and Poo (1998) measured timing-dependent potentiation and depression in cultured hippocampal neurons. Their reported timing window was narrow and asymmetric, and effects also depended on initial synaptic strength and postsynaptic cell type. The exponential pair window here is a candidate mathematical rule, not a universal biological law. [Primary study](https://www.gatsby.ucl.ac.uk/~pel/course_wuhan/papers/bi.poo_1998.pdf)

Song, Miller, and Abbott (2000) showed in modeling that pair STDP's network effects depend on competition and synaptic balance. E0004 isolates an independent synapse update and uses hard weight bounds; it does not test network competition. [Primary study](https://www.nature.com/articles/nn0900_919)

Frémaux, Sprekeler, and Gerstner (2010) analyze reward-modulated STDP and local eligibility traces, motivating later delayed-reward work rather than being part of E0004. [Study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6634722/)

**Known:** In this implementation, the sign of each update is set by the observed pair order and the magnitude by an exponential lag term. **Uncertain:** Whether this rule produces useful, unsaturated learning in a recurrent task, and whether it generalizes to unseen timing relationships. **Hypothesis:** The pair-STDP condition will separate the two synthetic order groups; symmetric Hebbian and no-learning controls will not.

## Method

- **Mechanisms:** additive pair STDP with an exponential 20 ms decay; symmetric co-activity Hebbian update; and no learning. Weights start from the same seeded [0.45, 0.55] distribution and are clipped to [0, 1].
- **Scale:** 1k, 10k, and 100k independent synapses; seeds 11, 23, and 47; 200 presentations per synapse.
- **Training:** each synapse receives a synthetic pre-before-post or post-before-pre group assignment. Lags are sampled from 5, 15, and 25 ms with configured jitter; a configured fraction of pair orders is reversed. All rules receive the same event counts.
- **Claimed held-out probes:** 8, 18, and 32 ms were excluded from training centers. The implementation calculates one averaged exponential strength and clips hypothetical positive/negative changes to the final weights. This does not measure learned task performance at each held-out interval; because the positive and negative update are largely independent of the interval identity and only weakly affected by clipping, the metric does not substantiate generalization to held-out timing.
- **Primary recorded metrics:** ROC AUC of learned weight for distinguishing the two assigned order groups, mean weight separation, the held-out order-specific delta, bound fractions, numeric failures, elapsed time, throughput, and process RSS.
- **Conditions:** 3 rules × 3 counts × 3 seeds × 3 jitter settings × 3 order-noise settings = 243.
- **Baselines:** symmetric Hebbian and no-learning controls. No independent task-learning baseline or network ablation is present.

## Reproduction

- Exact command: `agi-lab run configs/plasticity_pair_stdp_cpu.toml`
- Test command recorded by the implementation work: `python -m pytest -q` (see repository test suite; E0004-specific test outcomes were not separately captured in the run record).
- Environment: Windows 11, Python 3.13.4, NumPy 2.3.0, psutil 7.2.2, pytest 8.4.2, Intel64 CPU, 8 logical CPUs; approximately 4.13 GB available RAM at run start. CPU only.
- Configuration: `configs/plasticity_pair_stdp_cpu.toml`; seed 11 for the run wrapper and seeds 11, 23, 47 across conditions.
- Artifact: `runs/E0004_pair_stdp_order_learning-20261201T072047-6353e968/`; run record reports revision `ed282957b05e03f98ba52bff43fcc7a90c152ab8`, clean tree, metrics SHA-256 `075a6fa9e91f66bda135f5eab71649b979b65185ab42c76404a4558e0b9b5dfa`.

## Results

- 243/243 conditions completed; 2,430 metric events; zero non-finite weight failures.
- Total presentations: 1,798,200,000; wall time 70.21 s; peak sampled process RSS 43,155,456 bytes; peak sampled CPU 12.625% of system capacity.
- Averaged across sizes, seeds, and jitter settings, pair-STDP AUC was 1.000 at 0% order noise, 1.000 at 20%, and 0.9998 at 40%. Mean weight separation was 1.000, 0.993, and 0.412 respectively.
- The mean fraction at either weight bound, averaged over conditions, was 0.500 at 0% noise and 0.318 at 20% noise; it was near zero at 40% noise. At zero noise, mean separation of exactly 1.0 indicates complete separation at the bounds, not a calibrated or efficient code.
- Symmetric Hebbian AUC was 0.5 with zero group separation at each noise setting. No-learning AUC was about 0.506 with mean separation 0.0006, consistent with chance-level separation and small seeded sampling variation.
- The recorded held-out delta averaged 0.0043, 0.0056, and 0.0085 over the pair-STDP conditions as noise rose. This scalar is not evidence of held-out timing generalization: it averages hypothetical updates and does not compare task performance at 8, 18, and 32 ms.

## Interpretation and limitations

**Demonstrated narrowly:** the implementation's order-signed additive update separates synthetic groups under the sampled conditions, while the two controls do not. The effect weakens in mean separation at 40% corrupted pairings, although AUC stays high; this illustrates why AUC alone is insufficient when weights saturate or have small residual ordering.

**Not demonstrated:** meaningful held-out interval generalization, network task learning, causal credit assignment, retention, biological fidelity, or language capability. The training groups are assigned in advance, the generated input directly supplies each pair's order, the synapses are independent, and bounds can dominate the outcome. Jitter changes lag magnitude but not the update sign. The exponential window is symmetric in magnitude for the two orders, unlike the full diversity of measured biological windows.

The protocol should be treated as a component check, not milestone exit evidence. Preserve this run as-is. Any corrected metric or changed rule requires a new experiment ID and fresh preregistration before examining its evaluation results.

## Next decision

Continue Milestone 3 with E0005: test a plastic recurrent network on seeded temporal associations, evaluating trained pairs at held-out timing intervals. Preregister the task, split, and metrics; compare pair STDP, no plasticity, and an order-insensitive rule under matched network/input budgets. Measure held-out task accuracy, weight saturation, firing stability, retention after an interference phase, runtime, and memory. Do not advance to language modeling based on E0004.
