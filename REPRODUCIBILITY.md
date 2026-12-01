# Reproducibility

## Planned run record

Each run records a unique experiment/run ID, Git revision and dirty state when available (otherwise a SHA-256 source-tree snapshot), hypothesis, resolved configuration, seed, data manifest/version, start/end time and duration, hardware, OS/runtime/dependency versions, metrics, resource measurements, artifact paths, baseline/ablation links, and errors/exit status. The CLI source path is recorded; shell command text is recorded in the experiment record. See `VERSION_CONTROL.md` for branch and commit conventions.

## Planned controls

- Seed Python and any active numerical backends; the current runner seeds Python and optional NumPy. Record deterministic settings and known nondeterminism.
- Save resolved configuration, not only the input file.
- Keep generated run outputs separate from source and data manifests.
- Repeat smoke runs to check metadata and execution consistency; report when exact numerical determinism is not available.
- Document CPU and portable GPU/Colab setup paths before Milestone 0 is considered complete.
- Add backend-aware seeding, hardware/software capture, and accelerator memory/utilization measurements before Milestone 1 is considered complete.

## Validated local path

On the development workstation, Python 3.13.4 and pytest 8.4.2 were available. Installation completed with `python -m pip install -e ".[dev,profile]"`; pytest 8.4.2 was already present and psutil 7.2.2 was installed. Then `python -m pytest -q` passed all eight tests in 22.84 seconds, including 256 runs and 65,536 metric events. `agi-lab run configs/smoke.toml` completed with process sampling active and wrote a JSON record plus JSONL metrics. After Git setup, a further smoke run recorded commit `ee660ee17df69ccd2c0ba5aee5408041f7b73c62`, a clean working tree, and active process sampling. GPU measurement has not been implemented or verified; this is an open Milestone 1 requirement. Exploratory runs also retain a source snapshot when uncommitted.

Milestone 2 uses NumPy 2.3.0 on CPU; `numpy>=2.0` is declared in the optional `simulation` extra. The new neural tests pass from the installed editable source tree. A fresh package build with the updated extra was not repeated in the restricted-network tool environment because its isolated build could not fetch setuptools; NumPy was already installed on the workstation.
