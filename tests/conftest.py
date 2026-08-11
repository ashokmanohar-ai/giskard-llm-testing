from pathlib import Path

import pytest

from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.llm_service import CustomerSupportService


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def service():
    return CustomerSupportService(FakeAzureOpenAIClient())

