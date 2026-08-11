"""Console entry points kept thin so scripts and CI use the same code paths."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def _run(script: str) -> None:
    runpy.run_path(str(ROOT / "scripts" / script), run_name="__main__")


def evaluate_main() -> None:
    _run("run_evaluation.py")


def scan_main() -> None:
    _run("run_security_scan.py")


def gate_main() -> None:
    _run("check_quality_gate.py")

