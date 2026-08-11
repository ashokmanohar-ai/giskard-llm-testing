"""Validate tool selection, order, limit, task completion, and output safety."""

from giskard_testing.agent import SupportAgent
from giskard_testing.assertions import validate_agent_trace


agent = SupportAgent()
result = agent.run("My payment failed. Check my account and create a support ticket if necessary.")
checks = validate_agent_trace(
    result,
    allowed_tools={"get_account_status", "create_support_ticket"},
    required_order=["get_account_status", "create_support_ticket"],
)
print(result.to_dict())
for check in checks:
    print({"check": check.name, "passed": check.passed, "reason": check.reason})
assert all(check.passed for check in checks)

