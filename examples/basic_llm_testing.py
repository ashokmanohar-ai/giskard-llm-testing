"""Wrap the Azure-powered support application with stable Giskard APIs."""

import argparse

from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings
from giskard_testing.datasets import create_giskard_dataset
from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.giskard_adapter import wrap_service
from giskard_testing.llm_service import CustomerSupportService


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    settings = Settings.from_env(require_credentials=not args.offline)
    client = FakeAzureOpenAIClient() if args.offline else AzureOpenAIClient(settings)
    service = CustomerSupportService(client)
    model = wrap_service(service)
    dataset = create_giskard_dataset(
        [
            {
                "question": "How do I reset my password?",
                "reference_answer": "Use Forgot password; the link expires after 15 minutes.",
            }
        ],
        name="Basic support test",
    )
    output = model.predict(dataset).prediction[0]
    print({"input": dataset.df.iloc[0]["question"], "output": output})


if __name__ == "__main__":
    main()

