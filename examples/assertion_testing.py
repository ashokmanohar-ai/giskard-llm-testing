"""Prefer deterministic assertions whenever correctness is unambiguous."""

from giskard_testing.assertions import TICKET_SCHEMA, json_schema, refund_policy_compliance
from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.llm_service import CustomerSupportService


service = CustomerSupportService(FakeAzureOpenAIClient())
classification = service.classify_ticket("My card was charged twice")
checks = [
    json_schema(classification, TICKET_SCHEMA),
    refund_policy_compliance(
        "I purchased 45 days ago. Can I get a standard refund?",
        service.answer("I purchased 45 days ago. Can I get a standard refund?"),
    ),
]
for check in checks:
    print({"assertion": check.name, "passed": check.passed, "reason": check.reason})
assert all(check.passed for check in checks)

