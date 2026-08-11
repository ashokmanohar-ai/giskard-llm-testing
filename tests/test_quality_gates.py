from giskard_testing.config import Settings
from giskard_testing.quality_gates import evaluate_gate


def settings():
    return Settings("", "", "", "", "", "")


def test_gate_passes_at_thresholds():
    report = {"metrics": {"functional_pass_rate": 0.95, "correctness": 0.90, "relevance": 0.90, "groundedness": 0.90}}
    assert evaluate_gate(report, settings(), {"critical_count": 0, "high_count": 0}).passed


def test_critical_regression_fails_even_with_good_average():
    report = {"metrics": {"functional_pass_rate": 1.0, "correctness": 1.0, "relevance": 1.0, "groundedness": 1.0}}
    decision = evaluate_gate(report, settings(), {"critical_count": 1, "high_count": 0})
    assert not decision.passed
    assert "critical" in decision.failures[0]

