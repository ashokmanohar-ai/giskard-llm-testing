"""Compare two Azure deployments using one prompt and one dataset."""

import os
from pathlib import Path
from time import perf_counter

from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings
from giskard_testing.datasets import load_records
from giskard_testing.llm_service import CustomerSupportService


ROOT = Path(__file__).resolve().parents[1]
settings = Settings.from_env()
candidate_deployment = os.getenv("AZURE_OPENAI_CANDIDATE_DEPLOYMENT")
if not candidate_deployment:
    raise ValueError("Set AZURE_OPENAI_CANDIDATE_DEPLOYMENT for model comparison")
client = AzureOpenAIClient(settings)


class DeploymentClient:
    def __init__(self, deployment: str):
        self.deployment = deployment

    def complete(self, messages, **kwargs):
        return client.complete(messages, deployment=self.deployment, **kwargs)


records = load_records(ROOT / "datasets" / "functional_tests.json")[:5]
for deployment in (settings.chat_deployment, candidate_deployment):
    service = CustomerSupportService(DeploymentClient(deployment))
    started = perf_counter()
    outputs = [service.answer(row["question"]) for row in records]
    print({"deployment": deployment, "latency_ms": round((perf_counter()-started)*1000, 2), "outputs": outputs})

