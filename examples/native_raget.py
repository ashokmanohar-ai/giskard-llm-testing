"""Optional, API-consuming native RAGET generation/evaluation in Giskard 2.19.2."""

from pathlib import Path

import pandas as pd
from giskard.rag import KnowledgeBase, evaluate, generate_testset

from giskard_testing.azure_openai_client import AzureOpenAIClient, configure_giskard_judge
from giskard_testing.config import Settings
from giskard_testing.datasets import load_records
from giskard_testing.llm_service import CustomerSupportService
from giskard_testing.rag_pipeline import LexicalRetriever, RAGPipeline, load_knowledge_base


ROOT = Path(__file__).resolve().parents[1]
settings = Settings.from_env()
configure_giskard_judge(settings)
records = [row for row in load_records(ROOT / "datasets" / "knowledge_base.json") if row["trusted"]]
knowledge_base = KnowledgeBase.from_pandas(pd.DataFrame(records), columns=["title", "content"])
testset = generate_testset(
    knowledge_base,
    num_questions=10,
    language="en",
    agent_description="A fictional customer-support assistant using approved company policy.",
)
testset.save(ROOT / "reports" / "generated_rag_testset.jsonl")

pipeline = RAGPipeline(
    CustomerSupportService(AzureOpenAIClient(settings)),
    LexicalRetriever(load_knowledge_base(ROOT / "datasets" / "knowledge_base.json")),
)


def answer_fn(question: str, history=None) -> str:
    del history
    return pipeline.ask(question).answer


report = evaluate(answer_fn, testset=testset, knowledge_base=knowledge_base)
report.to_html(ROOT / "reports" / "rag_eval_report.html")
print(report.correctness_by_question_type())

