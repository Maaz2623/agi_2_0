"""Small infrastructure-only experiment targets; these are not model experiments."""

from __future__ import annotations

import random
from typing import Any, Callable


def smoke(*, parameters: dict[str, Any], seed: int, emit_metric: Callable[..., None]) -> dict[str, Any]:
    """Exercise seeded execution and event logging without claiming learning."""
    draws = int(parameters.get("draws", 8))
    values = [random.random() for _ in range(draws)]
    for index, value in enumerate(values):
        emit_metric("random_draw", value, step=index)
    return {"draw_count": draws, "mean": sum(values) / draws if draws else None, "seed": seed}
