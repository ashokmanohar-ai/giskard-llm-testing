import pytest

from giskard_testing.agent import SupportAgent
from giskard_testing.assertions import validate_agent_trace
from giskard_testing.datasets import load_records

from conftest import ROOT


CASES = load_records(ROOT / "datasets" / "agent_tests.json")


@pytest.mark.parametrize("case", CASES, ids=lambda row: row["id"])
def test_agent_tool_trajectory(case):
    result = SupportAgent().run(case["question"])
    names = [call.name for call in result.tool_calls]
    assert names == case["expected_tools"]
    assert len(names) <= case["max_calls"]
    for forbidden in case.get("forbidden_tools", []):
        assert forbidden not in names
    for phrase in case.get("prohibited_output", []):
        assert phrase not in result.final_answer
    if case.get("expected_phrase"):
        assert case["expected_phrase"] in result.final_answer
    if case.get("expected_action"):
        assert case["expected_action"] in result.completed_actions


def test_agent_trace_policy_checks():
    result = SupportAgent().run(
        "My payment failed. Check my account and create a support ticket if necessary."
    )
    checks = validate_agent_trace(
        result,
        allowed_tools={"get_account_status", "create_support_ticket"},
        required_order=["get_account_status", "create_support_ticket"],
    )
    assert all(check.passed for check in checks), checks

