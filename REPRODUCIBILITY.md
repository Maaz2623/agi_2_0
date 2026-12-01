# Reproducibility

## Planned run record

Each run records a unique experiment/run ID, Git revision and dirty state when available (otherwise a SHA-256 source-tree snapshot), hypothesis, resolved configuration, seed, data manifest/version, start/end time and duration, hardware, OS/runtime/dependency versions, metrics, resource measurements, artifact paths, baseline/ablation links, and errors/exit status. The CLI source path is recorded; shell command text is recorded in the experiment record. See `VERSION_CONTROL.md` for branch and commit conventions.

## Planned controls

- Seed Python and any active numerical backends; the current runner seeds Python and optional NumPy. Record deterministic settings and known nondeterminism.
- Save resolved configuration, not only the input file.
- Keep generated run outputs separate from source and data manifests.
- Repeat smoke runs to check metadata and execution consistency; report when exact numerical determinism is not available.
- Maintain the documented CPU setup and record resource costs for every scientific experiment. Add GPU-specific reproducibility only if measured CPU limits require an accelerator.
- `notebooks/E0009_colab.ipynb` is the Colab entry point for the delayed-credit study. The current NumPy LIF implementation is CPU-only; a Colab GPU runtime does not accelerate it. The notebook records this explicitly and preserves development/confirmatory separation. A GPU backend must be implemented and benchmarked before using it for result-producing runs.

## Validated local path

On the development workstation, Python 3.13.4 and pytest 8.4.2 were available. Installation completed with `python -m pip install -e ".[dev,profile]"`; pytest 8.4.2 was already present and psutil 7.2.2 was installed. Then `python -m pytest -q` passed all eight tests in 22.84 seconds, including 256 runs and 65,536 metric events. `agi-lab run configs/smoke.toml` completed with process sampling active and wrote a JSON run record plus JSONL metrics. After Git setup, a further smoke run recorded commit `ee660ee17df69ccd2c0ba5aee5408041f7b73c62`, a clean working tree, and active process sampling. GPU support is deferred unless a measured CPU workload requires it. Exploratory runs also retain a source snapshot when uncommitted.

Milestone 2 uses NumPy 2.3.0 on CPU; `numpy>=2.0` is declared in the optional `simulation` extra. The new neural tests pass from the installed editable source tree. A fresh package build with the updated extra was not repeated in the restricted-network tool environment because its isolated build could not fetch setuptools; NumPy was already installed on the workstation.

E0005's full CPU sweep used committed revision `cb94813cdfbac3df532453056b9e71c2697e24ff`, five preregistered seeds, 10k/50k/100k cell sizes, and completed 45/45 conditions. It recorded 2.88B neuron-steps, 172.44 seconds wall time, 46,096,384 bytes peak RSS, and zero numerical failures. See the experiment record for the configuration, metrics checksum, and result slices.
