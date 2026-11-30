# CPU-only development

AGI-LAB 2.0 currently targets CPU execution. No GPU runtime, CUDA package, or PyTorch installation is required. The experiment runner records the CPU/platform and available RAM; installing the optional `profile` extra enables process-level CPU and RAM sampling through `psutil`.

## Install and run

Use Python 3.11 or newer:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,profile]"
agi-lab run configs/smoke.toml
python -m pytest -q
```

The install includes `pytest` for tests and `psutil` for CPU/RAM profiling. There are no model-framework runtime dependencies. If network access is unavailable, run from the source tree with `$env:PYTHONPATH="src"` and use `python -m agi_lab.cli run configs/smoke.toml`; pytest must already be available to run the suite.

Package installation requires the build backend (`setuptools`) declared in `pyproject.toml`. If pip cannot reach its package index and has no cached copy, installation will fail before the project is installed.
