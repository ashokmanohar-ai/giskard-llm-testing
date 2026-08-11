"""Fail CI when configured quality or severity thresholds are violated."""

from pathlib import Path

from giskard_testing.config import Settings
from giskard_testing.quality_gates import evaluate_gate, load_json


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    settings = Settings.from_env(require_credentials=False)
    evaluation = load_json(ROOT / "reports" / "evaluation_results.json")
    security_path = ROOT / "reports" / "security_findings.json"
    security = load_json(security_path) if security_path.exists() else None
    decision = evaluate_gate(evaluation, settings, security)
    if not decision.passed:
        print("QUALITY GATE FAILED")
        for failure in decision.failures:
            print(f"- {failure}")
        return 1
    print("QUALITY GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

