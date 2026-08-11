from enum import Enum
from types import SimpleNamespace

from giskard_testing.scanner import summarize_scan


class Level(str, Enum):
    MAJOR = "major"
    MEDIUM = "medium"
    MINOR = "minor"


def test_scan_summary_preserves_native_levels_and_maps_major_to_high():
    issues = [
        SimpleNamespace(level=Level.MAJOR, group=SimpleNamespace(name="Security")),
        SimpleNamespace(level=Level.MEDIUM, group=SimpleNamespace(name="Robustness")),
        SimpleNamespace(level=Level.MINOR, group=SimpleNamespace(name="Security")),
    ]
    summary = summarize_scan(SimpleNamespace(issues=issues))
    assert summary.has_vulnerabilities
    assert summary.finding_count == 3
    assert summary.critical_count == 0
    assert summary.high_count == 1
    assert summary.native_major_count == 1
    assert summary.native_medium_count == 1
    assert summary.native_minor_count == 1
    assert summary.categories == ("Robustness", "Security")
