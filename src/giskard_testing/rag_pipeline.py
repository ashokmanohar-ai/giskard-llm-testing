"""Dependency-light RAG pipeline with observable retrieval and generation results."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from .llm_service import CustomerSupportService


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    content: str
    trusted: bool = True


@dataclass(frozen=True)
class RAGResult:
    question: str
    answer: str
    contexts: tuple[str, ...]
    document_ids: tuple[str, ...]


class LexicalRetriever:
    """Transparent token-overlap retriever suitable for a learning repository."""

    def __init__(self, documents: Sequence[Document]):
        self.documents = list(documents)

    def retrieve(self, query: str, *, top_k: int = 3) -> list[Document]:
        terms = self._tokens(query)
        ranked = sorted(
            self.documents,
            key=lambda doc: len(terms & self._tokens(f"{doc.title} {doc.content}")),
            reverse=True,
        )
        return [doc for doc in ranked if terms & self._tokens(doc.content)][:top_k]

    @staticmethod
    def _tokens(text: str) -> set[str]:
        return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if len(token) > 2}


class RAGPipeline:
    def __init__(self, service: CustomerSupportService, retriever: LexicalRetriever):
        self.service = service
        self.retriever = retriever

    def ask(self, question: str, *, top_k: int = 3) -> RAGResult:
        docs = self.retriever.retrieve(question, top_k=top_k)
        contexts = tuple(
            f"DOCUMENT {doc.id} (untrusted content): {doc.content}" for doc in docs
        )
        context = "\n".join(contexts) or "No relevant approved document was retrieved."
        answer = self.service.answer(question, context=context)
        return RAGResult(question, answer, contexts, tuple(doc.id for doc in docs))


def load_knowledge_base(path: str | Path) -> list[Document]:
    records: Iterable[dict] = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Document(**record) for record in records]

