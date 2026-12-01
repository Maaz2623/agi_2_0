# Experiment E0002: Temporal response across population scale

## Status and metadata
- Status: in progress; implementation and exploratory runs complete, final metric-audited sweep pending
- Date: 2026-12-01
- Code revision: to be recorded after implementation is committed
- Owner: AGI-LAB 2.0

## Research question and hypothesis

**Question:** How do a leaky rate unit, leaky integrate-and-fire (LIF) unit, and two-variable Izhikevich regular-spiking unit compare in temporal response diversity, stability, and CPU/RAM cost across several input families and population sizes?

**Hypotheses:**

1. At a reference steady input calibrated to 10 Hz, all three models should remain numerically stable on the calibration input and bounded held-out drives.
2. LIF and Izhikevich populations should exhibit different transient responses under paired pulses, ramps, frequency sweeps, correlated noise, and compound sequences even though the reference firing rate is matched.
3. The rate unit should have the lowest per-unit compute cost; the two-state Izhikevich unit should cost more than LIF at equal population size. These are hypotheses, not known results.

## Scientific basis and limits

- Izhikevich (2003) proposes a two-variable quadratic model with reset that reproduces multiple observed firing patterns at comparatively low simulation cost. It motivates a candidate with recovery dynamics, but does not establish broad input generalization or learned behavior. [Source](https://www.izhikevich.org/publications/spikes.pdf)
- Brunel (2000) analyzes sparse excitatory/inhibitory LIF networks and shows that network states depend on external drive and excitation/inhibition balance. The present experiment isolates units and populations first; recurrent E/I propagation is explicitly deferred. [Source](https://web.njit.edu/~horacio/AdvancedCompNeuro/downloads/Brunel_JCompNeurosci-2000.pdf)
- Vogels & Abbott (2005) study signal propagation in integrate-and-fire networks, supporting a later network-level follow-up, not a language claim. [Source](https://pubmed.ncbi.nlm.nih.gov/16291952/)

**Known:** these models have different state variables and response dynamics. **Uncertain:** their stability, cost, and relative temporal response under a common, broad synthetic stimulus protocol on this CPU. **Scope limit:** held-out stimulus families probe response robustness only; there is no learned representation or language task here.

## Method

- **Models:** first-order leaky rate control; LIF with refractory reset; regular-spiking Izhikevich with recovery state. Each model's drive scale is calibrated once on a constant reference input to 10 Hz, then frozen before held-out stimuli are evaluated.
- **Population sizes:** 1,000; 10,000; 50,000; 100,000 units.
- **Seeds:** 11, 23, 47 for population heterogeneity and stochastic input generation.
- **Calibration:** constant input only; do not tune against evaluation families.
- **Held-out synthetic input families:** step/pulse sequences; paired pulses with varied gaps; ramps; a low-to-high chirp; fast and slow correlated-noise drives; compound sequences joining distinct segments; shifted drive amplitude/noise. Use varied durations and randomized segment order where applicable.
- **Controls:** same normalized reference-drive target and timestep; identical stimulus envelopes by seed; small fixed per-unit heterogeneity; no learning, labels, hand-coded answer rules, recurrent connectivity, or selection based on held-out outcomes.
- **Metrics:** population rate and rate-distribution summaries; stimulus-to-rate correlation and lag; mean per-neuron ISI coefficient of variation and pooled short-interval fraction for spiking units; time-averaged silent/high-rate fractions; finite-state/numerical failure counts; wall time; neuron-step throughput; peak RSS and CPU sampling when available.
- **Scale protocol:** run every model, seed, stimulus family, and size. Stream per-step states and aggregate online rather than retaining a dense `neurons × time` tensor. Keep test outputs sliced by model, size, seed, stimulus family, and amplitude/noise shift.
- **Success criteria:** all conditions produce complete records, state values remain finite, and failures are reported without dropping conditions. No model is declared superior from a single aggregate score; report costs and temporal-response slices together.

## Reproduction

- Python: 3.11+; CPU only; NumPy will be declared in the simulation extra.
- Exact commands: to be recorded after implementation.
- Hardware: current workstation has 8 logical CPUs and 15.79 GiB RAM total (6.54 GiB available at planning time); repeat availability check before the long run.
- Configuration, code revision, package versions, commands, tests, and actual output: pending.

## Results

The exploratory and first clean-revision runs completed, but their response summaries used a final-state quiet fraction for the rate unit and pooled ISI variability across neurons. Those summaries are retained only as development checks. The metric definitions are corrected in code; the final large sweep is pending and its results will supersede exploratory values.

## Interpretation, limitations, and next decision

This is a broad mechanism characterization at population scale, not an LLM-like generalization benchmark. Synthetic temporal signals do not substitute for natural sensory or language data. Population size alone does not make a network large-scale in connectivity: this experiment has no synapses. If the models remain stable and their temporal costs are measured, the next experiment will add sparse E/I connectivity and measure signal transmission, propagation failure, synchrony, and stability across network sizes before any plasticity is added.
