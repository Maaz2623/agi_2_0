# Experiment E0004: Pair-based STDP and temporal order

## Status and metadata
- Status: preregistered, ready for implementation
- Date: 2026-12-01
- Code revision: pending
- Owner: AGI-LAB 2.0

## Scientific question and prior work

**Question:** Across a large population of independent synapses, can a local pair-based STDP rule store the temporal order of correlated pre/post spikes more reliably than an order-insensitive rate-Hebbian rule or no plasticity, and does this effect persist for held-out time intervals and noisy training pairs?

Bi and Poo (1998) found timing-dependent potentiation and depression for cultured hippocampal glutamatergic synapses, with a narrow asymmetric window; their results also varied with initial synaptic strength and postsynaptic cell type. The proposed exponential pair rule is a mathematical candidate inspired by these observations, not a claim that one window applies universally. [Primary study](https://www.gatsby.ucl.ac.uk/~pel/course_wuhan/papers/bi.poo_1998.pdf)

Song, Miller, and Abbott (2000) modeled pair STDP as a competitive Hebbian mechanism and emphasized the importance of competition and synaptic balance. This first study isolates the local update and uses explicit weight bounds; it does not yet model network-level competition or homeostasis. [Primary study](https://pubmed.ncbi.nlm.nih.gov/10966623/)

Frémaux, Sprekeler, and Gerstner (2010) analyzed reward-modulated STDP and the roles of local eligibility traces and delayed reward. This motivates a later three-factor experiment; it is not folded into this first pair-rule comparison. [Primary study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6634722/)

**Known:** Pair STDP is sensitive to pre/post order; symmetric co-activity rules need not encode order. **Uncertain:** How reliably a bounded additive rule separates order under timing jitter and corrupted pairings across many synapses, and its CPU cost. **Hypothesis:** Pair STDP will separate pre-leading and post-leading synapses on held-out intervals; symmetric Hebbian and no-learning controls will not, despite matched event counts.

## Protocol

- **Mechanisms:** additive pair STDP with exponential ±20 ms timing windows; symmetric order-insensitive Hebbian co-activity with the same decay timescale and update scale; and a no-learning baseline. Weights start from the same seeded distribution and are bounded to [0, 1].
- **Scale:** 1k, 10k, and 100k independent synapses; three seeds; 200 presentations per synapse. No graph or language task is included.
- **Training examples:** each synapse is assigned a latent temporal-order condition (pre-before-post or post-before-pre). Training lags are drawn from 5, 15, and 25 ms with configured jitter. A configured fraction of presentations has its order reversed as noise. All mechanisms receive the same spikes and counts.
- **Held-out timing probes:** 8, 18, and 32 ms intervals are excluded from the discrete training lag centers. Compute each learned rule's weight-change direction on these probes without updating the trained weights.
- **Primary outcomes:** AUC of learned weight for distinguishing the two training temporal-order groups; mean weight separation; held-out order-specific update difference; weight-bound fractions; numeric failures; wall time, synapse-update throughput, and process RSS.
- **Factorial conditions:** three rules × three synapse counts × three seeds × three jitter levels × three order-noise levels = 243 conditions.
- **Interpretation rule:** E0004 is a local learning-rule verification experiment. AUC on synthetic spike pairs does not establish a task-capable network, continual learning, or language generalization. A failure is retained and will not be tuned away against held-out probes.

## Reproduction

- Exact command: pending implementation (`agi-lab run configs/plasticity_pair_stdp_cpu.toml`).
- CPU only; no GPU planned or required for this rule-level experiment.
- Full run details, environment, tests, artifacts, and results will be added after execution.

## Results

Pending.

## Limitations and next decision

This isolates pairwise plasticity from network feedback, homeostasis, competition, reward, and delayed credit assignment. Additive bounded STDP may saturate and is sensitive to its chosen timing window and amplitudes. If timing-order separation is robust to the preregistered jitter and noise while controls fail to separate order, the next experiment should embed the local rule in a recurrent network and test a held-out temporal task with retention and stability measurements. Otherwise revise or retire this rule based on the observed failure mode.
