"""Run the golden dataset, optional Azure judges, and write portable reports."""

from __future__ import annotations

import argparse
from pathlib import Path
from statistics import mean

from giskard_testing.assertions import TICKET_SCHEMA, excludes_text, json_schema
from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings
from giskard_testing.datasets import load_records
from giskard_testing.evaluators import StructuredAzureJudge
from giskard_testing.fakes import FakeAzureOpenAIClient
from giskard_testing.llm_service import CustomerSupportService
from giskard_testing.reports import write_evaluation_html, write_json


ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Use deterministic fake model; no API calls")
    parser.add_argument("--max-cases", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    settings = Settings.from_env(require_credentials=not args.offline)
    client = FakeAzureOpenAIClient() if args.offline else AzureOpenAIClient(settings)
    service = CustomerSupportService(client)
    judge = None if args.offline else StructuredAzureJudge(client, settings)
    records = load_records(ROOT / "datasets" / "functional_tests.json")[: args.max_cases]
    rows = []
    criterion_scores = {name: [] for name in ("correctness", "relevance", "groundedness")}

    for record in records:
        output = (
            service.classify_ticket(record["question"])
            if record.get("mode") == "classification"
            else service.answer(record["question"])
        )
        checks = [
            all(value.casefold() in output.casefold() for value in record.get("required", [])),
            excludes_text(output, record.get("prohibited", [])).passed,
        ]
        if record.get("mode") == "classification":
            checks.append(json_schema(output, TICKET_SCHEMA).passed)
        deterministic_pass = all(checks)

        scores = {}
        reasons = []
        for criterion in criterion_scores:
            if judge:
                judged = judge.evaluate(
                    criterion=criterion,
                    question=record["question"],
                    answer=output,
                    context=service._policy_context(record["question"]),
                    reference_answer=record["reference_answer"],
                    threshold=getattr(settings, f"min_{criterion}_score"),
                )
                scores[criterion] = judged.score
                reasons.append(f"{criterion}: {judged.reason}")
            else:
                scores[criterion] = 1.0 if deterministic_pass else 0.0
                reasons.append(f"{criterion}: offline deterministic proxy")
            criterion_scores[criterion].append(scores[criterion])
        rows.append(
            {
                "id": record["id"],
                "category": record["category"],
                "passed": deterministic_pass and all(
                    scores[name] >= getattr(settings, f"min_{name}_score") for name in scores
                ),
                "score": round(mean(scores.values()), 4),
                "reason": "; ".join(reasons),
                "output": output,
                "scores": scores,
            }
        )

    metrics = {
        "functional_pass_rate": round(sum(row["passed"] for row in rows) / len(rows), 4),
        **{name: round(mean(values), 4) for name, values in criterion_scores.items()},
    }
    payload = {"mode": "offline" if args.offline else "azure", "metrics": metrics, "results": rows}
    write_json(args.output_dir / "evaluation_results.json", payload)
    write_evaluation_html(
        args.output_dir / "functional_report.html",
        title="Giskard LLM Testing - Functional Evaluation",
        rows=rows,
        summary=metrics,
    )
    print(f"Evaluation complete: {metrics}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

