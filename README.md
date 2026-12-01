# AGI-LAB 2.0

AGI-LAB 2.0 is a research project investigating language learning through biologically inspired neural computation. The long-term target is approximately 100 million parameters; this is a scaling goal, not a starting design or capability claim.

## Current status

Milestone 1 is evidence complete for CPU development. No neural model, language training pipeline, or scientific benchmark result exists yet. `Agents.md` is the project charter and controls scope and research practice.

## Quick start

Use Python 3.11 or newer. With network access, install the package and development tools:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,profile,simulation]"
agi-lab run configs/smoke.toml
python -m pytest -q
```

For a source-tree run without installing the package, set `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH = "src"`) before running `python -m agi_lab.cli run configs/smoke.toml` or `python -m pytest -q`. This path was used in the restricted-network environment. The smoke experiment checks only runner, seed, and metric recording; it does not test learning.

Optional `profile` installs `psutil` for process CPU/RAM sampling. Optional `simulation` installs NumPy for CPU neural experiments. The project is CPU-only; no GPU or deep-learning framework package is required.

## Project map

- `ROADMAP.md` — milestone states and evidence required to advance.
- `ARCHITECTURE.md` — proposed components and boundaries.
- `RESEARCH_LOG.md` — evidence, prior work, and open questions.
- `EXPERIMENT_INDEX.md` — experiment registry.
- `BENCHMARKS.md` — protocols and results (none yet).
- `DECISIONS.md` — accepted and pending decisions.
- `KNOWN_LIMITATIONS.md`, `FAILED_EXPERIMENTS.md`, `RESEARCH_REGISTER.md` — limitations, negative results, and open research questions.
- `DATA.md`, `REPRODUCIBILITY.md`, `CPU_ONLY.md` — data governance, repeatability, and CPU setup.
- `VERSION_CONTROL.md` — branch, commit, and artifact conventions.
- `experiments/` — self-contained experiment plans and records.
- `configs/` — version-controlled run configurations.
- `src/agi_lab/` — configuration, runner, CLI, seeding, environment capture, profiling, infrastructure smoke target, and Milestone 2 candidate-unit experiments.
- `tests/` — focused component, CLI integration, failure-path, and scale checks.
- `runs/` — generated outputs; kept out of version control except small, intentional examples.

The suite's scale check executes 256 separate runs and records 65,536 metric events. Increase this as runtime and hardware budgets allow; it is infrastructure stress coverage, not evidence of neural or language-model scaling.

## Research boundaries

The original AGI-LAB project remains an untouched, read-only source of ideas. No language behavior will be hard-coded through templates or answer rules. All claims require held-out evidence and documented baselines.
