"""Azure judge with score, pass/fail, criterion, and concise explanation."""

from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings
from giskard_testing.evaluators import StructuredAzureJudge


settings = Settings.from_env()
judge = StructuredAzureJudge(AzureOpenAIClient(settings), settings)
result = judge.evaluate(
    criterion="groundedness",
    question="Can customers receive refunds after 90 days?",
    answer="The documented standard window is 30 days.",
    context="Standard refunds are allowed only within 30 days of purchase.",
    reference_answer="The policy supports only 30 days.",
    threshold=settings.min_groundedness_score,
)
print(result.to_dict())

