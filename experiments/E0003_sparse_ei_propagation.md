# Experiment E0003: Sparse recurrent E/I signal propagation

## Status and metadata
- Status: proposed, preregistered before implementation
- Date: 2026-12-01
- Code revision: pending
- Owner: AGI-LAB 2.0

## Research question and hypothesis

**Question:** In sparse recurrent leaky integrate-and-fire networks, how do network size, stimulus family, and inhibitory strength affect propagation beyond externally stimulated cells, population activity, synchrony, stability, and CPU cost?

**Scientific basis:** Brunel (2000) analyzes sparse excitatory/inhibitory LIF networks and reports asynchronous and synchronous regimes that vary with external drive and E/I balance. It also discusses finite-size effects; measuring multiple N is therefore necessary. The model here is a deliberately simpler finite CPU simulator, not an exact replication of Brunel's phase diagram. [Primary source](https://web.njit.edu/~horacio/AdvancedCompNeuro/downloads/Brunel_JCompNeurosci-2000.pdf)

**Known:** Recurrent E/I feedback can alter global activity and synchrony; sparse topology changes the dynamics and cost. **Uncertain:** Whether this implementation propagates pulsed synthetic input at useful CPU scales, how propagation varies with inhibition and temporal input, and where instability appears. **Hypothesis:** Coupled E/I networks will recruit non-input neurons more than the disconnected control; stronger inhibition will reduce recruitment and can reduce excessive activity. Outcomes may depend on size and stimulus, so no single aggregate score will select a mechanism.

## Method

- **Network:** random fixed-outdegree sparse graph, 80% excitatory and 20% inhibitory LIF units, 32 outgoing recurrent edges per neuron, fixed 1 ms step, 20 ms membrane constant, 5 ms synaptic-current constant, 2 ms refractory period.
- **Scales:** 1,000; 10,000; and 50,000 cells. Outdegree stays fixed so edge count grows linearly with N.
- **Stimuli:** step/pulse, paired pulses, chirp, and slow correlated-noise envelopes from the existing seeded generator. Each drives a fixed 5% sample of excitatory input cells; the varied waveform is delivered only to those cells.
- **Conditions:** coupling scales 0, 0.5, 1.0, and 2.0; inhibitory gain multipliers 0.5, 1.0, and 2.0 are crossed with each scale. Coupling 0 is the disconnected control. Excitatory weights, topology, input subset, and drive are held fixed across each matched condition group.
- **Seeds:** 11, 23, and 47. Every size × seed × stimulus × coupling condition is run.
- **Primary outcomes:** fraction of non-input cells recruited; non-input spikes per input-cell spike; excitatory/inhibitory rate; squared coefficient of variation of 10 ms population-rate bins as a size-normalized synchrony proxy; finite-state failures and maximum voltage; wall time, throughput, and process RAM.
- **Controls:** disconnected coupling estimates direct input response; identical seed-specific topology and input subset are reused across matched coupling conditions. No plasticity, learned answer rules, or parameter selection against outcomes.
- **Success criteria:** complete records for every condition, finite bounded state, non-input response above disconnected control in at least one predeclared recurrent setting, and cost reported by scale. A null/failed propagation result is valid evidence and will not be retuned away.

## Reproduction

- Exact command: pending implementation (`agi-lab run configs/neural_ei_scale_cpu.toml`).
- CPU only; no GPU is planned or expected for this milestone experiment.
- Full config, code revision, hardware/software, tests, run record, and metrics artifact will be recorded after execution.

## Results

Pending final audited run. During the exploratory full-scale run, the initial synchrony metric was the variance-to-mean ratio of raw population spike counts. As expected mathematically, this grew with population size and was not appropriate for comparing scales. It is replaced before the final run by squared coefficient of variation of binned population rate, which is invariant to multiplying all counts by population size. The earlier run remains in `runs/` as a development result and is not used for the final synchrony comparison.

## Interpretation, limitations, and next decision

The graph is random and unstructured, the input is synthetic, and this study has no synaptic learning or language data. Recruitment and Fano factor are coarse network measures, not semantic processing. This simplified model cannot reproduce all details of Brunel's parameterization or establish LLM-like generalization. Results will determine whether network propagation and CPU resource evidence are sufficient to advance within Milestone 2 or whether the simulator needs a documented revision.
