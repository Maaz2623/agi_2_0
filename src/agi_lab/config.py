"""TOML configuration parsing and validation."""

from __future__ import annotations

import tomllib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RunConfig:
    experiment_id: str
    hypothesis: str
    callable: str
    seed: int
    parameters: dict[str, Any]
    data_manifest: str | None
    output_root: str


def load_config(path: str | Path) -> RunConfig:
    source = Path(path)
    with source.open("rb") as stream:
        raw = tomllib.load(stream)
    required = ("experiment_id", "hypothesis", "callable", "seed")
    missing = [key for key in required if key not in raw]
    if missing:
        raise ValueError(f"Missing required configuration keys: {', '.join(missing)}")
    exp_id = raw["experiment_id"]
    hypothesis = raw["hypothesis"]
    target = raw["callable"]
    seed = raw["seed"]
    if not isinstance(exp_id, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", exp_id):
        raise ValueError("experiment_id must be a non-empty path-safe string")
    if not isinstance(hypothesis, str) or not hypothesis.strip():
        raise ValueError("hypothesis must be a non-empty string")
    if not isinstance(target, str) or ":" not in target:
        raise ValueError("callable must use 'module:function' format")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    params = raw.get("parameters", {})
    if not isinstance(params, dict):
        raise ValueError("parameters must be a TOML table")
    manifest = raw.get("data_manifest")
    if manifest is not None and not isinstance(manifest, str):
        raise ValueError("data_manifest must be a path string when provided")
    return RunConfig(
        experiment_id=exp_id,
        hypothesis=hypothesis,
        callable=target,
        seed=seed,
        parameters=params,
        data_manifest=manifest,
        output_root=str(raw.get("output_root", "runs")),
    )
