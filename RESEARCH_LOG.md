# Research log

This file records research sources, claims, limitations, and implications for each experiment.

## 2026-12-01 — Milestone 3: pair-STDP component audit and network follow-up

Bi and Poo (1998) measured timing-dependent potentiation and depression in cultured hippocampal neurons, including dependence on initial synaptic strength and cell type; this supports treating a chosen exponential update as a candidate, not as a universal rule. [Primary study](https://www.gatsby.ucl.ac.uk/~pel/course_wuhan/papers/bi.poo_1998.pdf) Song, Miller, and Abbott (2000) modeled pair STDP with competition and synaptic balance, motivating a network-level test beyond independent synapses. [Primary study](https://www.nature.com/articles/nn0900_919) Vogels et al. (2011) modeled inhibitory plasticity as a way to maintain balanced activity and support synaptic memories; it motivates measuring activity and deferring the extra mechanism until an isolated comparison is understood. [Primary study](https://pubmed.ncbi.nlm.nih.gov/22075724/)

E0004's recorded run completed 243 conditions with zero non-finite weights. Pair-STDP separated assigned synthetic order groups, while symmetric Hebbian and no-learning controls stayed near chance. However, the low-noise pair-STDP weights saturated at both bounds and the scalar held-out timing metric did not separately measure response at each held-out interval. Treat the result as preliminary local component evidence; it does not establish interval generalization, network learning, or retention. Details and aggregate slices are in [E0004](experiments/E0004_pair_stdp_order_learning.md).

### Experiment E0005 outcome

The preregistered run tested 10k/50k/100k E/I LIF networks, five confirmatory seeds, and pair-STDP, symmetric Hebbian, and no-learning conditions (45 runs; 2.88B neuron-steps; 945 metric events). Pair-STDP scored 1.00 successor accuracy for every seed at all three scales and retained 1.00 original-cycle accuracy after the 20-repeat reversed-cycle interference. Symmetric Hebbian averaged 0.30/0.55/0.65 and no-learning 0.40/0.30/0.40 at the three sizes. The transition-frequency baseline scored 1.00, matching pair-STDP on this deterministic task. All states remained finite; pair-STDP weights did not saturate. Peak RSS was 46.1 MB and wall time was 172.44 seconds. Full protocol and limitations are in [E0005](experiments/E0005_recurrent_temporal_association.md).

This supports network learning on the defined synthetic sequence task, not superiority to a simple lookup strategy, broad sequence generalization, or language learning. The E0005 run used the clean committed revision; its seed list excluded the separate development pilot.

**Open question:** Can reward-modulated STDP with eligibility traces learn under delayed feedback, and can homeostatic mechanisms improve retention/stability under larger and more varied interference? Compare those mechanisms at matched CPU scale and event budgets before closing Milestone 3.

## E0006 research basis — delayed reward and synaptic eligibility

Pair-STDP leaves a local timing-dependent eligibility signal, while a later global reward gates whether that trace changes synaptic strength. Izhikevich's 2007 model uses a slowly decaying synaptic tag to link millisecond spike timing to reward delivered seconds later; this is a theoretical model, not proof that one time constant works generally. [Izhikevich (2007), primary paper](https://www.izhikevich.org/publications/dastdp.pdf)

Florian (2007) analytically derives reward-modulated STDP rules, including a version with a decaying synapse-specific eligibility trace. [Primary study](https://pubmed.ncbi.nlm.nih.gov/17444757/) Frémaux, Sprekeler, and Gerstner (2010) analyze functional requirements for reward-modulated STDP and show why reward prediction/error structure matters for behavioral learning. E0006 therefore supplies explicit balanced positive and negative reward outcomes and does not claim reward prediction is learned. [Primary study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6634722/)

E0006 preregisters a one-second trace constant and reward delays of 0, 250, 1,000, and 2,000 ms on the E0005 recurrent task. It tests how trace decay changes retrieval; implementation and results are pending.

## Open questions

- Which operating ranges keep recurrent activity useful and finite when a local plasticity rule is added?
- Which spike-based and non-spiking network alternatives should be compared under a matched learning budget?
- How should E/I activity measures be validated against suitable network baselines before interpreting task-learning results?

## 2026-12-01 — Milestone 2: candidate neuron dynamics

### Prior work

- Izhikevich's primary 2003 paper defines a two-state quadratic spiking model with a recovery variable and reset. It reports reproducing multiple cortical firing and bursting patterns and presents the model as a compromise between simple integrate-and-fire computation and richer voltage dynamics. These are model-level results, not evidence of learned or language generalization. [Izhikevich (2003), author-hosted paper](https://www.izhikevich.org/publications/spikes.pdf)
- Brunel's primary 2000 analysis studies sparsely connected excitatory/inhibitory leaky integrate-and-fire networks and describes asynchronous, synchronous, and oscillatory activity regimes that vary with external drive and excitation/inhibition balance. This motivates later network tests and warns that one input condition is insufficient. [Brunel (2000), paper](https://web.njit.edu/~horacio/AdvancedCompNeuro/downloads/Brunel_JCompNeurosci-2000.pdf)
- Vogels and Abbott's primary 2005 study examines signal propagation in integrate-and-fire networks, including synchronous propagation and rate-fluctuation propagation. This is relevant to a later Milestone 2 network experiment; it does not support claims about language processing. [Vogels & Abbott (2005), PubMed record](https://pubmed.ncbi.nlm.nih.gov/16291952/)

### Open question

At what CPU and memory cost do simple rate and leaky integrate-and-fire units, versus a two-variable Izhikevich unit, maintain stable, distinct temporal responses across stimulus families not used for reference calibration? How does that comparison change as an independent population scales from 1,000 to 100,000 units?

### Experiment E0002 outcome

Use a matched 10 Hz steady-drive reference to set each model's input scale, then freeze those settings. Compare a leaky rate unit, LIF unit, and regular-spiking Izhikevich unit over step/pulse, paired-pulse, ramp, chirp, fast/slow correlated-noise, compound-sequence, and shifted-amplitude inputs. Run three fixed seeds at 1k, 10k, 50k, and 100k independent units, using online summary statistics so activity traces are not stored for every unit and timestep. Report response rate, temporal tracking/lag, inter-spike variability where applicable, silent/high-rate fractions, finite-state checks, elapsed time, throughput, and peak RAM by model, stimulus slice, seed, and population size.

The stimulus families after the reference calibration were held out from parameter selection. The run completed 288 conditions and 23.184B neuron-steps in 446 seconds, with zero numerical failures and 47.3 MB peak process RSS. The rate, LIF, and Izhikevich population means were 7.75, 13.57, and 8.81 Hz across the full synthetic input distribution. This measures response robustness and temporal cost for independent populations; it does not measure learning, task generalization, or language capability. Full results and interpretive limits are in [E0002](experiments/E0002_temporal_population_scale.md).

### Experiment E0003 — sparse recurrent E/I propagation

Brunel's 2000 analysis derives and studies sparse excitatory/inhibitory LIF networks with synchronous and asynchronous regimes dependent on external drive, E/I balance, and synaptic timescales. E0003 implements a simplified finite CPU model rather than replicating that model's parameterization. [Brunel (2000), primary paper](https://web.njit.edu/~horacio/AdvancedCompNeuro/downloads/Brunel_JCompNeurosci-2000.pdf)

The preregistered study varied population size (1k/10k/50k), four synthetic temporal input envelopes, four recurrent-coupling scales, three inhibitory gain multipliers, and three seeds with a matched fixed-outdegree random graph. Across 432 conditions and 8.784B neuron-steps, all states remained finite. The 50k network had 1.6M directed edges; the clean CPU run took 271.56 seconds and peaked at 52.6 MB process RSS.

The disconnected control produced no downstream activity. At 50k cells and coupling 1.0, increasing inhibitory gain from 0.5 to 2 reduced mean downstream recruitment from 28.9% to 15.1% and downstream rate from 2.47 to 1.38 Hz. At coupling 2.0/gain 0.5, recruitment reached 71.6% and mean downstream rate 189 Hz; 27 of 432 conditions exceeded 100 Hz downstream mean, with a maximum of 286.44 Hz. All conditions avoided numeric failures, but this high-rate regime is an activity limitation, not validated physiological behavior. The normalized population-rate CV squared at coupling 1.0/gain 1.0 stayed near 3.64 across all three sizes, while rate and recruitment also remained similar across sizes in that regime.

An exploratory run exposed that raw population-count Fano-like variance scales with population size. That metric was not used for the final analysis; it was replaced before the final committed run with squared CV of 10 ms population-rate bins and covered by a regression test. E0003 supports recurrent signal propagation and size-cost characterization on CPU. It does not test synaptic learning, semantic representations, or language generalization. Full protocol and run record are in [E0003](experiments/E0003_sparse_ei_propagation.md).
