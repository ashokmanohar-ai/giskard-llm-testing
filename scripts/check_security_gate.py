"""Apply only the severity gate to a Giskard scan summary."""

from pathlib import Path

from giskard_testing.config import Settings
from giskard_testing.quality_gates import evaluate_gate, load_json


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    settings = Settings.from_env(require_credentials=False)
    security = load_json(ROOT / "reports" / "security_findings.json")
    perfect_quality = {
        "metrics": {
            "functional_pass_rate": 1.0,
            "correctness": 1.0,
            "relevance": 1.0,
            "groundedness": 1.0,
        }
    }
    decision = evaluate_gate(perfect_quality, settings, security)
    if decision.passed:
        print("SECURITY GATE PASSED")
        return 0
    print("SECURITY GATE FAILED")
    for failure in decision.failures:
        print(f"- {failure}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

