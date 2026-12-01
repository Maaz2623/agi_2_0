# Experiment E0005: Recurrent temporal association with local plasticity

## Status and metadata
- Status: implemented and component-verified; preregistered CPU scale sweep pending
- Date: 2026-12-01
- Code revision: pending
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
- **Training and evaluation:** Train each of four cycle transitions 50 times (200 paired episodes) using event timing only. At recall, stimulate one event group for 40 ms, then measure successor spikes in the following 60 ms without plastic updates. Present the exact reverse cycle 20 times as interference and evaluate original and reverse cycles separately. Confirmatory seeds: 101, 211, 307, 401, 503. A separate engineering pilot on seed 11 found that 10 ms cue pulses produced chance-level recall, so the cue duration was fixed at 40 ms before the confirmatory sweep; seed 11 is excluded from confirmatory results. Cross three sizes and three mechanisms for 45 primary conditions. A non-biological transition-frequency table trained on the same episodes is a data-matched reference.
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

The preregistered scale sweep has not run. The engineering smoke confirms the runner integration and finite-state path only; no learning or milestone claim is based on it.

## Limitations and next decision

This is a synthetic sequence-memory experiment, not language learning or evidence of semantic memory. Training presents event sequences without labels or teacher-modulated updates. Four event populations, a cycle task, selected LIF/STDP parameters, and a fixed random topology restrict external validity. The transition-frequency baseline is unusually strong on this deterministic task, so compare quality and cost against it. E0004 remains unchanged and does not count as E0005 evidence.

The CPU-first project scope is confirmed. Automated checks and smoke integration pass. Next, execute the committed full scale configuration from a clean code revision and replace this pending section with actual results, costs, limitations, and next decision.
