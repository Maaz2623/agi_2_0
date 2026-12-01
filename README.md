# AGI-LAB 2.0

AGI-LAB 2.0 is a research project investigating language learning through biologically inspired neural computation. The long-term target is approximately 100 million parameters; this is a scaling goal, not a starting design or capability claim.

## Current status

Milestones 0–2 are evidence complete for the current CPU-first scope. Milestone 3 is in progress: E0005 showed pair-STDP learning a synthetic sequence; E0006 showed reward-modulated eligibility working through 2-second delays; and E0007 showed slow synaptic scaling reducing weight saturation while preserving cue accuracy across 10k–100k cells. A transition-frequency reference matched those results, and E0007 lowered immediate-reward response margin. E0008 is preregistered to test learning from network-generated spikes on random seed-specific associations, with large CPU scales and a held-out data-matched baseline. No language training pipeline or language benchmark result exists yet. `Agents.md` is the project charter and controls scope and research practice.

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

Optional `profile` installs `psutil` for process CPU/RAM sampling. Optional `simulation` installs NumPy for CPU neural experiments. GPU support is deferred unless measured CPU workloads require it.

## Project map

- `ROADMAP.md` — milestone states and evidence required to advance.
- `ARCHITECTURE.md` — proposed components and boundaries.
- `RESEARCH_LOG.md` — evidence, prior work, and open questions.
- `EXPERIMENT_INDEX.md` — experiment registry.
- `BENCHMARKS.md` — protocols and scientific characterization results; no language benchmark yet.
- `DECISIONS.md` — accepted and pending decisions.
- `KNOWN_LIMITATIONS.md`, `FAILED_EXPERIMENTS.md`, `RESEARCH_REGISTER.md` — limitations, negative results, and open research questions.
- `DATA.md`, `REPRODUCIBILITY.md`, `CPU_ONLY.md` — data governance, repeatability, and CPU setup.
- `VERSION_CONTROL.md` — branch, commit, and artifact conventions.
- `experiments/` — self-contained experiment plans and records.
- `configs/` — version-controlled run configurations.
- `src/agi_lab/` — configuration, runner, CLI, seeding, environment capture, profiling, infrastructure smoke target, Milestone 2 neural computation, and Milestone 3 local-plasticity experiments.
- `tests/` — focused component, CLI integration, failure-path, and scale checks.
- `runs/` — generated outputs; kept out of version control except small, intentional examples.

The foundation scale check executes 256 separate runs and records 65,536 metric events. E0003 completed 432 conditions through 50,000 recurrent neurons. E0004 tested 100,000 independent synapses; E0005 completed a 45-condition recurrent learning sweep through 100,000 cells on CPU. These are neural mechanism results, not evidence of language-model capability or scaling.

## Research boundaries

The original AGI-LAB project remains an untouched, read-only source of ideas. No language behavior will be hard-coded through templates or answer rules. All claims require held-out evidence and documented baselines.
