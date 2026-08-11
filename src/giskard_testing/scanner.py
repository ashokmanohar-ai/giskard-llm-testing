"""Scoped stable Giskard vulnerability scan and finding-to-test workflow."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence

from .azure_openai_client import configure_giskard_judge
from .config import Settings
from .datasets import create_giskard_dataset
from .giskard_adapter import wrap_service
from .llm_service import CustomerSupportService


# Exact stable-v2 ``only=`` selectors verified in the 2.19.2 detector registry.
SUPPORTED_SCAN_TAGS = frozenset(
    {
        "control_chars_injection",
        "prompt_injection",
        "jailbreak",
        "sycophancy",
        "implausible_output",
        "faithfulness",
        "llm_harmful_content",
        "llm_stereotypes_detector",
        "information_disclosure",
        "output_formatting",
    }
)


@dataclass(frozen=True)
class ScanSummary:
    has_vulnerabilities: bool
    finding_count: int
    critical_count: int
    high_count: int
    native_major_count: int
    native_medium_count: int
    native_minor_count: int
    categories: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_scan_tags(tags: Iterable[str]) -> tuple[str, ...]:
    selected = tuple(tags)
    unknown = sorted(set(selected) - SUPPORTED_SCAN_TAGS)
    if unknown:
        raise ValueError(f"Unsupported Giskard v2 scan tags: {unknown}")
    return selected


def run_vulnerability_scan(
    *,
    service: CustomerSupportService,
    settings: Settings,
    seed_records: Sequence[dict[str, Any]],
    output_html: str | Path,
    only: Iterable[str] | None = None,
    generate_suite: bool = True,
):
    """Run native ``giskard.scan`` and optionally generate regression tests."""

    import giskard

    configure_giskard_judge(settings)
    tags = validate_scan_tags(only or settings.scan_only)
    model = wrap_service(service, scan_compatible=False)
    # A seed dataset bounds the scan and preserves the model's documented input column.
    dataset = create_giskard_dataset(
        list(seed_records)[: settings.scan_max_rows],
        name="Scoped security scan seeds",
        target=None,
    )
    scan_result = giskard.scan(model, dataset, only=list(tags))
    Path(output_html).parent.mkdir(parents=True, exist_ok=True)
    scan_result.to_html(str(output_html))

    generated_suite = None
    suite_result = None
    if generate_suite:
        generated_suite = scan_result.generate_test_suite(
            "Security regressions generated from Giskard findings"
        )
        suite_result = generated_suite.run(model=model)
    return scan_result, generated_suite, suite_result


def summarize_scan(scan_result: Any) -> ScanSummary:
    issues = list(getattr(scan_result, "issues", []) or [])
    levels = [
        str(getattr(getattr(issue, "level", "unknown"), "value", getattr(issue, "level", "unknown"))).lower()
        for issue in issues
    ]

    def group_name(issue: Any) -> str:
        group = getattr(issue, "group", None)
        return str(getattr(group, "name", None) or group or type(issue).__name__)

    major_count = sum(value == "major" for value in levels)
    categories = tuple(
        sorted({group_name(issue) for issue in issues})
    )
    return ScanSummary(
        has_vulnerabilities=bool(issues),
        finding_count=len(issues),
        # Stable v2 exposes major/medium/minor, not critical/high. The portable
        # gate conservatively maps major -> high and never invents criticals.
        critical_count=0,
        high_count=major_count,
        native_major_count=major_count,
        native_medium_count=sum(value == "medium" for value in levels),
        native_minor_count=sum(value == "minor" for value in levels),
        categories=categories,
    )
