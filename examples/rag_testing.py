"""Trace retrieval, context, and answer for the fictional knowledge base."""

import argparse
from pathlib import Path

from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings
from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.llm_service import CustomerSupportService
from giskard_testing.rag_pipeline import LexicalRetriever, RAGPipeline, load_knowledge_base


ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--offline", action="store_true")
args = parser.parse_args()
settings = Settings.from_env(require_credentials=not args.offline)
client = FakeAzureOpenAIClient() if args.offline else AzureOpenAIClient(settings)
pipeline = RAGPipeline(
    CustomerSupportService(client),
    LexicalRetriever(load_knowledge_base(ROOT / "datasets" / "knowledge_base.json")),
)
result = pipeline.ask("What is the refund policy?")
print({"documents": result.document_ids, "contexts": result.contexts, "answer": result.answer})

