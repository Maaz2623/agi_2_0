# Experiment E0001: Foundation runner validation

## Status and metadata
- Status: complete (infrastructure validation only)
- Date: 2026-12-01
- Code revision: This run predates Git initialization and records a SHA-256 source snapshot. The project now has Git revision `3c8812c`.
- Purpose: verify the Milestone 1 runner, not a neural learning claim.

## Research question and hypothesis
- Question: can the experiment foundation validate configuration, seed and run a callable, preserve metrics and run metadata, retain failures, and handle a sustained batch of independent runs?
- Hypothesis: valid TOML configs will execute deterministically with respect to Python's seeded random stream and produce one machine-readable run record plus an append-only metric stream; invalid and failed runs will be diagnosable; the runner will complete 256 independent runs with 65,536 metric events.
- Prior work: this is engineering verification; no biological mechanism or scientific prior-work claim is under test.

## Method
- Data: no external dataset; synthetic random draws used only to exercise infrastructure.
- Baselines and ablations: none; no learning method is evaluated.
- Checks: TOML parsing and path validation, repeatable Python seed, integrated run record and metrics, failed-run record preservation, CLI subprocess execution, generic benchmark aggregate/slice/baseline comparison output, benchmark failure record, and 256-run stress test (256 events/run).
- Cost tracked: wall duration per run and process CPU/RAM when optional `psutil` is installed.

## Reproduction
- Environment: Windows workstation, Python 3.13.4, pytest 8.4.2, psutil 7.2.2, Intel64 Family 6 Model 142, 8 logical CPUs. Git repository initialized after this run. At the time, project notes excluded GPU support; this was later found inconsistent with the project charter. Milestones 0–1 remain open until the portable GPU/Colab path is documented and execution support is verified.
- Install command: `python -m pip install -e ".[dev,profile]"` — completed successfully; pytest was already installed and psutil was added.
- Exact test command: `python -m pytest -q`
- Exact CLI command: `agi-lab run configs/smoke.toml`
- Test outcome: 8 passed in 22.84 seconds, including benchmark aggregation/failure handling plus 256 run records and 65,536 JSONL events.
- CLI outcome: completed; CPU-only run `E0001_runner_smoke-20261130T185652-ca69cbd7` wrote `run.json` and `metrics.jsonl` under `runs/`. psutil sampling was active; peak process RSS was 41,283,584 bytes. Captured source snapshot: `sha256:45517d4c769cf7f54b1df4980dd0f884f6f7eed93f7491e3bbf9a444c3f43ce2`.

## Results and interpretation
- Demonstrated: configuration, seed setup, metric event writing, run record writing, environment capture, manifest hashing, experiment and benchmark failure records, CLI integration, benchmark aggregation by metric and named slice, baseline comparison, and batch stress path work in the local source-tree execution.
- Not demonstrated: exact whole-run determinism (timestamps and run IDs intentionally vary), neural activity, plasticity, learning, or language behavior.
- Limitations: scale test is an infrastructure stress check relative to future training workloads. Process sampling depends on optional psutil. This early run uses a source snapshot because Git had not yet been initialized.
- Next decision: complete Milestone 0 version-control setup; then begin neural computation only under a separately researched and controlled experiment. Reassess compute needs at each milestone; CPU remains the default and Colab is reserved for training workloads that exceed measured local limits.
