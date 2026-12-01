# CPU development and Colab

CPU remains the validated execution path. Colab notebooks are now part of the workflow for long-running studies and durable artifacts. The current E0009 LIF implementation uses NumPy and therefore remains CPU-only even on a GPU runtime. The full 10k/50k/100k, five-seed E0009 matrix is estimated at 1–2 hours on CPU from the measured pilot, which justifies a GPU implementation study; do not claim GPU speedup until a CUDA backend is implemented and compared against CPU on fixed seeds. The CPU runner records CPU/platform and available RAM; installing the optional `profile` extra enables process-level CPU and RAM sampling through `psutil`.

## GPU/Colab status

No GPU backend is currently implemented. Use [the E0009 Colab notebook](notebooks/E0009_colab.ipynb) for the reproducible Colab entry point. Any future GPU path must remain optional, preserve CPU reproducibility, and demonstrate matched outputs plus measured speed, memory, and stability.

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
