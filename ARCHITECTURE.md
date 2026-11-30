# Architecture

## Status

Milestone 1 runner implemented. Neural computation and learning architecture remain unselected and unimplemented.

## Proposed project layout

```text
src/agi_lab/
  config/       validated configuration and schema
  experiments/  experiment lifecycle and registry interfaces
  runtime/      seeding, environment capture, resource profiling
  metrics/      metric definitions and structured event output
  benchmark.py  task-agnostic result aggregation and record writer
  neural/       future neural computation components (Milestone 2+)
configs/        versioned experiment configurations
experiments/    plans and records, one folder per experiment
tests/          focused unit/component/integration checks
data/           manifests and documentation only; raw data stays external
runs/           generated run records and artifacts, normally ignored by Git
```

## Run flow

Configuration + hypothesis + data manifest → validation → seed/environment capture → experiment component → metrics/events → immutable run record and artifact references. A run should fail early on invalid configuration and should retain failure metadata when execution fails.

## Boundaries and alternatives

The runner does not depend on a neural model or learning rule. Python 3.11+ is selected because TOML parsing is available in the standard library; the runtime has no required third-party dependencies. pytest is a development extra and psutil is optional for CPU/RAM profiling. The current project scope is CPU-only. TOML is the configuration format. Transformers, spiking units, recurrent/state-space methods, rate models, and hybrid approaches remain research alternatives, not settled architecture.
