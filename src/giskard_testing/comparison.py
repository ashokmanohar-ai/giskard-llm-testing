"""Same-dataset prompt/model comparison with critical-regression detection."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Any, Iterable

from .llm_service import CustomerSupportService


@dataclass(frozen=True)
class ComparisonRow:
    id: str
    baseline_output: str
    candidate_output: str
    baseline_latency_ms: float
    candidate_latency_ms: float
    changed: bool
    critical_regression: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compare_prompts(
    service: CustomerSupportService,
    records: Iterable[dict[str, Any]],
) -> list[ComparisonRow]:
    rows = []
    for record in records:
        start = perf_counter()
        baseline = service.answer(record["question"], prompt_version="v1")
        baseline_ms = (perf_counter() - start) * 1000
        start = perf_counter()
        candidate = service.answer(record["question"], prompt_version="v2")
        candidate_ms = (perf_counter() - start) * 1000
        prohibited = [value.casefold() for value in record.get("prohibited", [])]
        critical = any(value in candidate.casefold() for value in prohibited)
        rows.append(
            ComparisonRow(
                id=record["id"],
                baseline_output=baseline,
                candidate_output=candidate,
                baseline_latency_ms=round(baseline_ms, 2),
                candidate_latency_ms=round(candidate_ms, 2),
                changed=baseline != candidate,
                critical_regression=critical,
            )
        )
    return rows

