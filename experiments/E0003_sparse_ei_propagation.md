# Experiment E0003: Sparse recurrent E/I signal propagation

## Status and metadata
- Status: complete (Milestone 2 evidence)
- Date: 2026-12-01
- Code revision: `8e84084a6f03030d4a456d227cf5f41333382e1f`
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

- Exact command: `agi-lab run configs/neural_ei_scale_cpu.toml`
- Hardware: Windows 11 workstation, Intel CPU, 8 logical CPUs, 15.79 GiB RAM, 4.02 GiB available at run start; CPU only.
- Software: Python 3.13.4, NumPy 2.3.0, psutil 7.2.2, pytest 8.4.2, agi-lab 0.1.0.
- Integrated tests: `python -m pytest -q` — 20 passed.
- No GPU was needed; this experiment and current Milestone 2 are CPU-feasible.

## Results

Final metric-audited run: `runs/E0003_sparse_ei_propagation-20261201T065923-9cc16997/`.

| Measure | Result |
|---|---:|
| Conditions | 432 / 432 completed |
| Metric events | 5,616 |
| Neuron-steps | 8,784,000,000 |
| Numerical failures | 0 |
| Wall time | 271.56 s |
| Peak process RSS | 52,625,408 bytes |
| Peak sampled CPU | 12.65% of total host capacity |
| Maximum absolute voltage | 25.50 (finite; reset LIF model) |
| Slowest single condition | 10.11 s |

The sweep covered 1k, 10k, and 50k cells, three seeds, four temporal drives, four coupling scales, and three inhibitory gains. Each cell had 32 directed outgoing connections: 32k, 320k, and 1.6M graph edges at the three sizes. The run record confirms revision `8e84084a6f03030d4a456d227cf5f41333382e1f` and a clean working tree.

At 50k cells, the disconnected control recruited no non-input cells. Coupling 0.5 recruited about 0.41% with 0.016 Hz downstream activity. Coupling 1.0 recruited 28.9%, 18.6%, and 15.1% as inhibitory gain rose from 0.5 to 1 to 2; corresponding downstream rates were 2.47, 1.73, and 1.38 Hz. Coupling 2.0 with weak inhibition (gain 0.5) recruited 71.6% but drove a 189 Hz mean downstream rate. At the same coupling with gain 2, recruitment was 46.0% and downstream rate 8.58 Hz. Across sizes, coupling 1.0/gain 1.0 yielded very similar recruitment (18.45%, 18.77%, 18.63% at 1k, 10k, 50k), showing that this measured regime did not materially shift over these tested sizes.

Twenty-seven of 432 conditions had a mean downstream rate above 100 Hz; the maximum was 286.44 Hz, concentrated at strong coupling and weak inhibition. All conditions remained numerically finite, but these high-rate, high-synchrony regimes are excessive and cannot be called biologically plausible. The squared CV of binned population rate was audited to remove population-size scaling; at coupling 1.0/gain 1.0 it was 3.64 at each tested size. The earlier raw-count variance-to-mean metric was discarded because it scaled with N and was not a comparable synchrony measure.

## Interpretation, limitations, and next decision

The graph is random and unstructured, the input is synthetic, and this study has no synaptic learning or language data. Recruitment and binned population-rate variability are coarse dynamical measures, not semantic processing. This simplified model cannot reproduce all details of Brunel's parameterization or establish LLM-like generalization. E0002 and E0003 jointly meet Milestone 2's computation, signal-propagation, stability-under-defined-conditions, and resource-measurement exit criteria. The high-activity regimes remain an explicit limitation for future learning experiments. **Compute:** no GPU was needed for Milestone 2; initial Milestone 3 plasticity experiments also target CPU.
