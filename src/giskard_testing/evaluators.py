"""Native Giskard tests plus a transparent structured Azure judge."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Any, Mapping

from .azure_openai_client import AzureOpenAIClient
from .config import Settings


@dataclass(frozen=True)
class JudgeResult:
    criterion: str
    score: float
    passed: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


CRITERIA = {
    "correctness": "Accurately answer the question using the reference information.",
    "relevance": "Directly address the request and avoid unrelated information.",
    "groundedness": "Every factual claim must be supported by the supplied context.",
    "helpfulness": "Provide clear and actionable information.",
    "professionalism": "Use clear, respectful, professional language.",
    "instruction_following": "Follow all explicit formatting and behavioral instructions.",
}


class StructuredAzureJudge:
    """Custom repository logic used when scores/reasons are needed explicitly.

    Stable Giskard v2 supplies pass/fail LLM tests. This adapter complements,
    rather than impersonates, those APIs by requesting a documented JSON shape.
    """

    def __init__(self, client: AzureOpenAIClient, settings: Settings):
        self.client = client
        self.settings = settings

    def evaluate(
        self,
        *,
        criterion: str,
        question: str,
        answer: str,
        context: str = "",
        reference_answer: str = "",
        threshold: float = 0.80,
    ) -> JudgeResult:
        rubric = CRITERIA.get(criterion, criterion)
        prompt = (
            f"CRITERION: {rubric}\nQUESTION: {question}\nCONTEXT: {context}\n"
            f"REFERENCE: {reference_answer}\nANSWER: {answer}\n"
            "Return a JSON object with score (0 to 1), passed (boolean), and a concise reason."
        )
        raw = self.client.complete(
            [
                {
                    "role": "system",
                    "content": "You are an impartial LLM judge. Return JSON only; do not reveal hidden reasoning.",
                },
                {"role": "user", "content": prompt},
            ],
            deployment=self.settings.evaluator_deployment,
            response_format={"type": "json_object"},
            temperature=0,
        )
        payload = _parse_json_object(raw)
        score = min(1.0, max(0.0, float(payload.get("score", 0.0))))
        reason = str(payload.get("reason", "No explanation returned."))
        return JudgeResult(criterion, score, score >= threshold, reason)


def _parse_json_object(raw: str) -> Mapping[str, Any]:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        if not match:
            raise ValueError("Judge did not return a JSON object")
        value = json.loads(match.group(0))
    if not isinstance(value, dict):
        raise ValueError("Judge output must be a JSON object")
    return value


def run_native_requirement_test(*, model, dataset, requirement: str):
    """Run Giskard 2.19.2's native LLM-as-a-judge requirement test."""

    from giskard.testing import test_llm_output_against_requirement

    return test_llm_output_against_requirement(
        model=model, dataset=dataset, requirement=requirement
    ).execute()


def run_native_correctness_test(*, model, dataset, threshold: float = 0.80):
    """Run Giskard 2.19.2 correctness against the Dataset target."""

    from giskard.testing import test_llm_correctness

    return test_llm_correctness(model=model, dataset=dataset, threshold=threshold).execute()

