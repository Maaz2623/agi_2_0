# CPU development and portable GPU path status

CPU is the default and validated development path. The project charter also requires a portable GPU/Colab path. That path is not yet implemented or verified: the current package has no GPU backend, GPU-aware seeding, accelerator metadata capture, or GPU memory profiling. Do not treat this document or CPU execution as satisfying the GPU requirement. The CPU runner records CPU/platform and available RAM; installing the optional `profile` extra enables process-level CPU and RAM sampling through `psutil`.

## GPU/Colab status

GPU execution is an open foundation task. Before using a GPU run as evidence, select an optional backend, document a clean Colab setup that does not alter CPU setup, add backend-aware seed and environment capture, measure accelerator memory/utilization where available, and run a reproducible GPU smoke experiment. Record unavailable accelerator metrics explicitly. Until then, use the CPU commands below.

## Install and run

Use Python 3.11 or newer:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,profile,simulation]"
agi-lab run configs/smoke.toml
python -m pytest -q
```

The install includes `pytest` for tests, `psutil` for CPU/RAM profiling, and NumPy for vectorized CPU neural simulations. There are no GPU or deep-learning framework dependencies. If network access is unavailable, run from the source tree with `$env:PYTHONPATH="src"` and use `python -m agi_lab.cli run configs/smoke.toml`; pytest and NumPy must already be available for the full suite.

Package installation requires the build backend (`setuptools`) declared in `pyproject.toml`. If pip cannot reach its package index and has no cached copy, installation will fail before the project is installed.
