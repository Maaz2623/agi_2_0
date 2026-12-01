# Architecture

## Status

Milestone 2 is evidence complete; Milestones 0, 1, and 3 remain in progress. The CPU runner is implemented, but the charter-required portable GPU/Colab path is not. E0002 characterized rate, LIF, and Izhikevich populations; E0003 adds a sparse fixed-outdegree recurrent E/I LIF simulator; E0004 checks a local pair-STDP update on independent synthetic synapses. E0004 does not establish a task-capable learning architecture. No synaptic learning architecture has been selected.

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

The runner does not depend on a neural model or learning rule. Python 3.11+ is selected because TOML parsing is available in the standard library; the runtime has no required third-party dependencies. pytest is a development extra and psutil is optional for CPU/RAM profiling. NumPy is an optional `simulation` extra used to vectorize CPU neural populations. CPU is the validated baseline; an optional GPU backend and Colab setup remain required foundation work. TOML is the configuration format. Rate, LIF, and Izhikevich units are Milestone 2 comparison candidates, not an integrated or selected architecture. Transformers, other spiking units, recurrent/state-space methods, associative models, and hybrid approaches remain research alternatives.
