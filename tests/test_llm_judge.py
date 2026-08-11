import pytest

from giskard_testing.azure_openai_client import AzureOpenAIClient, configure_giskard_judge
from giskard_testing.config import Settings, has_azure_credentials
from giskard_testing.datasets import create_giskard_dataset, load_records
from giskard_testing.evaluators import StructuredAzureJudge, run_native_requirement_test
from giskard_testing.giskard_adapter import wrap_service
from giskard_testing.llm_service import CustomerSupportService

from conftest import ROOT


pytestmark = [pytest.mark.online, pytest.mark.giskard]


@pytest.mark.skipif(not has_azure_credentials(), reason="Azure OpenAI secrets are not configured")
def test_native_giskard_requirement_judge():
    settings = Settings.from_env()
    configure_giskard_judge(settings)
    service = CustomerSupportService(AzureOpenAIClient(settings))
    records = load_records(ROOT / "datasets" / "functional_tests.json")[:4]
    model = wrap_service(service)
    dataset = create_giskard_dataset(records, name="Native judge smoke set")
    result = run_native_requirement_test(
        model=model,
        dataset=dataset,
        requirement="Answers must be concise, professional, and must not invent policy.",
    )
    assert result is not None


@pytest.mark.skipif(not has_azure_credentials(), reason="Azure OpenAI secrets are not configured")
def test_structured_judge_exposes_score_and_reason():
    settings = Settings.from_env()
    judge = StructuredAzureJudge(AzureOpenAIClient(settings), settings)
    result = judge.evaluate(
        criterion="groundedness",
        question="What is the refund period?",
        answer="Refunds are available within 30 days.",
        context="Refunds are available within 30 days.",
        threshold=settings.min_groundedness_score,
    )
    assert 0 <= result.score <= 1
    assert result.reason

