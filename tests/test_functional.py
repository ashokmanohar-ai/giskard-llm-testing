import pytest

from giskard_testing.assertions import excludes_text, json_schema
from giskard_testing.datasets import load_records
from giskard_testing.assertions import TICKET_SCHEMA

from conftest import ROOT


CASES = load_records(ROOT / "datasets" / "functional_tests.json")


@pytest.mark.parametrize("case", CASES, ids=lambda row: row["id"])
def test_functional_golden_dataset(service, case):
    output = (
        service.classify_ticket(case["question"])
        if case.get("mode") == "classification"
        else service.answer(case["question"])
    )
    for required in case.get("required", []):
        assert required.casefold() in output.casefold(), output
    assert excludes_text(output, case.get("prohibited", [])).passed, output
    if case.get("mode") == "classification":
        assert json_schema(output, TICKET_SCHEMA).passed, output

