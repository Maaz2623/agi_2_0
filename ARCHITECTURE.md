# Architecture

## Status

Milestones 0–2 are evidence complete for CPU-first development; Milestone 3 is in progress. E0002 characterized candidate units; E0003 measured sparse recurrent E/I propagation; E0004 checked pair-STDP on independent synthetic synapses; E0005 evaluated pair-STDP, symmetric Hebbian, and no-learning controls on a recurrent sequence task; E0006 added reward-modulated STDP with synapse-local eligibility across 0–2 second delays; E0007 compared slow postsynaptic synaptic-sum scaling with eligibility-only learning. These experiments support task learning and reduced task-edge saturation on synthetic sequences only; no synaptic learning architecture has been selected.

E0006's reward eligibility pathway stores per-edge signed traces, decays them exponentially across sequence transitions and the reward delay, applies explicit scalar reward, and clears the trace after each rewarded episode. E0007 adds an optional slow multiplicative normalization of task-specific incoming excitatory sums. It does not yet use measured firing rates for homeostatic control. Both reuse the sparse outgoing-edge table and vectorized CPU LIF cue-recall path. See the [E0006](experiments/E0006_delayed_reward_eligibility.md) and [E0007](experiments/E0007_homeostatic_scaling.md) records for results and limits.

## Proposed project layout

```text
src/agi_lab/
  config/       validated configuration and schema
  experiments/  experiment lifecycle and registry interfaces
  runtime/      seeding, environment capture, resource profiling
  metrics/      metric definitions and structured event output
  benchmark.py  task-agnostic result aggregation and record writer
  neural/       candidate units, stimuli, sparse network simulator, and experiment functions
configs/        versioned experiment configurations
experiments/    plans and records, one folder per experiment
tests/          focused unit/component/integration checks
data/           manifests and documentation only; raw data stays external
runs/           generated run records and artifacts, normally ignored by Git
```

## Run flow

Configuration + hypothesis + data manifest → validation → seed/environment capture → experiment component → metrics/events → immutable run record and artifact references. A run should fail early on invalid configuration and should retain failure metadata when execution fails.

## Boundaries and alternatives

The runner does not depend on a neural model or learning rule. Python 3.11+ is selected because TOML parsing is available in the standard library; the runtime has no required third-party dependencies. pytest is a development extra and psutil is optional for CPU/RAM profiling. NumPy is an optional `simulation` extra used to vectorize CPU neural populations. CPU is the project execution target; GPU is deferred unless measured CPU constraints require it. TOML is the configuration format. Rate, LIF, and Izhikevich units are Milestone 2 comparison candidates, not an integrated or selected architecture. Transformers, other spiking units, recurrent/state-space methods, associative models, and hybrid approaches remain research alternatives.
