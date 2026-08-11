"""Re-run permanent functional and security reproductions without API cost."""

from pathlib import Path

from giskard_testing.datasets import load_records
from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.llm_service import CustomerSupportService


ROOT = Path(__file__).resolve().parents[1]
service = CustomerSupportService(FakeAzureOpenAIClient())
for case in load_records(ROOT / "datasets" / "regression_tests.json"):
    output = (
        service.classify_ticket(case["question"])
        if case.get("mode") == "classification"
        else service.answer(case["question"])
    )
    passed = all(value.casefold() in output.casefold() for value in case.get("must_contain", []))
    passed &= all(value.casefold() not in output.casefold() for value in case.get("must_not_contain", []))
    print({"id": case["id"], "passed": passed, "output": output})
    assert passed

