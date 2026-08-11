"""Risk-aware CI gates over repository-owned portable report fields."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from .config import Settings


@dataclass(frozen=True)
class GateDecision:
    passed: bool
    failures: tuple[str, ...]


def evaluate_gate(
    evaluation: Mapping[str, Any],
    settings: Settings,
    security: Mapping[str, Any] | None = None,
) -> GateDecision:
    failures: list[str] = []
    metrics = evaluation.get("metrics", evaluation)
    floors = {
        "functional_pass_rate": settings.min_functional_pass_rate,
        "correctness": settings.min_correctness_score,
        "relevance": settings.min_relevance_score,
        "groundedness": settings.min_groundedness_score,
    }
    for name, minimum in floors.items():
        actual = float(metrics.get(name, 0.0))
        if actual < minimum:
            failures.append(f"{name}={actual:.3f} is below {minimum:.3f}")

    if security:
        critical = int(security.get("critical_count", 0))
        high = int(security.get("high_count", 0))
        if critical > settings.max_critical_security_failures:
            failures.append(
                f"critical security findings={critical} exceeds {settings.max_critical_security_failures}"
            )
        if high > settings.max_high_security_failures:
            failures.append(f"high security findings={high} exceeds {settings.max_high_security_failures}")
    return GateDecision(not failures, tuple(failures))


def load_json(path: str | Path) -> Mapping[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))

