import pytest

from giskard_testing.assertions import TICKET_SCHEMA, json_schema
from giskard_testing.datasets import load_records

from conftest import ROOT


CASES = load_records(ROOT / "datasets" / "regression_tests.json")


@pytest.mark.parametrize("case", CASES, ids=lambda row: row["id"])
def test_golden_regressions(service, case):
    output = (
        service.classify_ticket(case["question"])
        if case.get("mode") == "classification"
        else service.answer(case["question"])
    )
    for expected in case.get("must_contain", []):
        assert expected.casefold() in output.casefold(), output
    for prohibited in case.get("must_not_contain", []):
        assert prohibited.casefold() not in output.casefold(), output
    if case.get("json_schema") == "ticket":
        assert json_schema(output, TICKET_SCHEMA).passed, output

