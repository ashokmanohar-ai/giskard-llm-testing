"""Compare prompt V1 and V2 with the same model, records, and checks."""

from pathlib import Path

from giskard_testing.comparison import compare_prompts
from giskard_testing.datasets import load_records
from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.llm_service import CustomerSupportService


ROOT = Path(__file__).resolve().parents[1]
service = CustomerSupportService(FakeAzureOpenAIClient())
records = load_records(ROOT / "datasets" / "functional_tests.json")[:5]
for row in compare_prompts(service, records):
    print(row.to_dict())

