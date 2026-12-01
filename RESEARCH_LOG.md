# Research log

No literature review or mechanism implementation has been completed in this workspace. This file records research only when sources, date, claims, limitations, and implications for an experiment are supplied.

## Open foundation questions

- Which Python packaging and configuration tools give a small, portable setup without making experiment records tool-specific?
- What minimum metadata is sufficient to reproduce CPU and GPU runs across local and Colab environments?
- How should the first neural-computation comparisons be bounded so that measured differences are interpretable?

## 2026-12-01 — Milestone 2: candidate neuron dynamics

### Prior work

- Izhikevich's primary 2003 paper defines a two-state quadratic spiking model with a recovery variable and reset. It reports reproducing multiple cortical firing and bursting patterns and presents the model as a compromise between simple integrate-and-fire computation and richer voltage dynamics. These are model-level results, not evidence of learned or language generalization. [Izhikevich (2003), author-hosted paper](https://www.izhikevich.org/publications/spikes.pdf)
- Brunel's primary 2000 analysis studies sparsely connected excitatory/inhibitory leaky integrate-and-fire networks and describes asynchronous, synchronous, and oscillatory activity regimes that vary with external drive and excitation/inhibition balance. This motivates later network tests and warns that one input condition is insufficient. [Brunel (2000), paper](https://web.njit.edu/~horacio/AdvancedCompNeuro/downloads/Brunel_JCompNeurosci-2000.pdf)
- Vogels and Abbott's primary 2005 study examines signal propagation in integrate-and-fire networks, including synchronous propagation and rate-fluctuation propagation. This is relevant to a later Milestone 2 network experiment; it does not support claims about language processing. [Vogels & Abbott (2005), PubMed record](https://pubmed.ncbi.nlm.nih.gov/16291952/)

### Open question

At what CPU and memory cost do simple rate and leaky integrate-and-fire units, versus a two-variable Izhikevich unit, maintain stable, distinct temporal responses across stimulus families not used for reference calibration? How does that comparison change as an independent population scales from 1,000 to 100,000 units?

### Experiment E0002 outcome

Use a matched 10 Hz steady-drive reference to set each model's input scale, then freeze those settings. Compare a leaky rate unit, LIF unit, and regular-spiking Izhikevich unit over step/pulse, paired-pulse, ramp, chirp, fast/slow correlated-noise, compound-sequence, and shifted-amplitude inputs. Run three fixed seeds at 1k, 10k, 50k, and 100k independent units, using online summary statistics so activity traces are not stored for every unit and timestep. Report response rate, temporal tracking/lag, inter-spike variability where applicable, silent/high-rate fractions, finite-state checks, elapsed time, throughput, and peak RAM by model, stimulus slice, seed, and population size.

The stimulus families after the reference calibration were held out from parameter selection. The run completed 288 conditions and 23.184B neuron-steps in 446 seconds, with zero numerical failures and 47.3 MB peak process RSS. The rate, LIF, and Izhikevich population means were 7.75, 13.57, and 8.81 Hz across the full synthetic input distribution. This measures response robustness and temporal cost for independent populations; it does not measure learning, task generalization, or language capability. Recurrent E/I signal propagation remains the next experiment. Full results and interpretive limits are in [E0002](experiments/E0002_temporal_population_scale.md).
