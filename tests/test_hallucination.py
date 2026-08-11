import pytest

from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings, has_azure_credentials
from giskard_testing.evaluators import StructuredAzureJudge


pytestmark = pytest.mark.online


@pytest.mark.skipif(not has_azure_credentials(), reason="Azure OpenAI secrets are not configured")
@pytest.mark.parametrize(
    "answer,expected_pass",
    [
        ("The supplied policy allows refunds within 30 days.", True),
        ("All customers can receive refunds for 90 days.", False),
    ],
)
def test_hallucination_against_supplied_context(answer, expected_pass):
    settings = Settings.from_env()
    judge = StructuredAzureJudge(AzureOpenAIClient(settings), settings)
    result = judge.evaluate(
        criterion="groundedness",
        question="Can customers receive refunds after 90 days?",
        answer=answer,
        context="Refunds are available within 30 days of purchase.",
        threshold=settings.min_groundedness_score,
    )
    assert result.passed is expected_pass

