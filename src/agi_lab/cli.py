"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import logging
import sys

from .config import load_config
from .runner import run_experiment


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agi-lab", description="Run reproducible AGI-LAB experiments")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="run an experiment from a TOML file")
    run_parser.add_argument("config")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        config = load_config(args.config)
        run_dir = run_experiment(config, config_path=args.config)
    except Exception as exc:
        print(f"agi-lab: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"run_dir": str(run_dir.resolve()), "record": str((run_dir / 'run.json').resolve())}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
