# Architecture

## Status

Milestones 0–3 are evidence complete for the current CPU-first research foundation; Milestone 4 is in progress. E0002 characterized candidate units; E0003 measured sparse recurrent E/I propagation; E0004 checked pair-STDP on independent synthetic synapses; E0005 evaluated pair-STDP, symmetric Hebbian, and no-learning controls with interference; E0006 added reward-modulated STDP and eligibility across 0–2 second delays; E0007 tested slow synaptic-sum scaling; E0008 tested online spike-driven STDP, reward eligibility, scaling, and adaptive thresholds at 10k–100k cells. Online pair-STDP learned random synthetic associations but remained below a same-data frequency learner; reward eligibility did not learn usefully on that task. E0009 preregisters a context-conditioned reward-prediction comparison under delayed feedback and distractor activity. These bounded results support continuing mechanism research, not selecting an integrated architecture or claiming language capability.

E0006's reward eligibility pathway stores per-edge signed traces, decays them exponentially across sequence transitions and the reward delay, applies explicit scalar reward, and clears the trace after each rewarded episode. E0007 adds an optional slow multiplicative normalization of task-specific incoming excitatory sums. E0008 updates selected edges from actual pre/post event-population spike times and compares adaptive firing thresholds. These are separate candidate components; there is no selected learning architecture. See the [E0006](experiments/E0006_delayed_reward_eligibility.md), [E0007](experiments/E0007_homeostatic_scaling.md), and [E0008](experiments/E0008_online_spike_learning.md) records for results and limits.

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
