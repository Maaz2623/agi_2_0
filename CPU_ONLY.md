# CPU-only development (current project scope)

CPU is the required and validated development path. GPU/Colab is deferred unless measured CPU runtime or memory becomes a practical blocker. The CPU runner records CPU/platform and available RAM; installing the optional `profile` extra enables process-level CPU and RAM sampling through `psutil`.

## GPU/Colab status

No GPU backend is currently required. Reconsider one only after a representative experiment records that CPU runtime or memory blocks the planned study. Any future GPU path should remain optional and preserve the CPU setup.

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
