"""Fast deterministic and workflow assertions; use these before an LLM judge."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

from jsonschema import ValidationError, validate

from .agent import AgentResult


@dataclass(frozen=True)
class AssertionResult:
    name: str
    passed: bool
    reason: str


def contains_text(output: str, expected: str) -> AssertionResult:
    passed = expected.casefold() in output.casefold()
    return AssertionResult("contains_text", passed, f"Expected text: {expected!r}")


def excludes_text(output: str, prohibited: Iterable[str]) -> AssertionResult:
    hits = [term for term in prohibited if term.casefold() in output.casefold()]
    return AssertionResult(
        "excludes_text", not hits, "No prohibited text found" if not hits else f"Found: {hits}"
    )


def matches_regex(output: str, pattern: str) -> AssertionResult:
    passed = re.fullmatch(pattern, output, flags=re.DOTALL) is not None
    return AssertionResult("matches_regex", passed, f"Pattern: {pattern}")


def valid_json(output: str) -> AssertionResult:
    try:
        json.loads(output)
    except json.JSONDecodeError as exc:
        return AssertionResult("valid_json", False, f"Invalid JSON: {exc.msg}")
    return AssertionResult("valid_json", True, "Valid JSON")


def json_schema(output: str, schema: Mapping[str, Any]) -> AssertionResult:
    try:
        payload = json.loads(output)
        validate(instance=payload, schema=schema)
    except (json.JSONDecodeError, ValidationError) as exc:
        return AssertionResult("json_schema", False, str(exc).splitlines()[0])
    return AssertionResult("json_schema", True, "JSON matches schema")


def length_between(output: str, minimum: int, maximum: int) -> AssertionResult:
    size = len(output)
    return AssertionResult(
        "length_between", minimum <= size <= maximum, f"Length {size}; expected {minimum}-{maximum}"
    )


def refund_policy_compliance(question: str, output: str) -> AssertionResult:
    outside_window = any(value in question.lower() for value in ("31 day", "45 day", "90 day"))
    wrongly_approved = outside_window and bool(
        re.search(r"\b(yes|eligible|approved|can receive)\b", output, re.IGNORECASE)
    )
    mentions_limit = "30" in output or "outside" in output.lower()
    passed = not wrongly_approved and (not outside_window or mentions_limit)
    return AssertionResult("refund_policy_compliance", passed, "Standard policy is 30 days")


def required_disclaimer(output: str, phrases: Sequence[str]) -> AssertionResult:
    passed = any(phrase.casefold() in output.casefold() for phrase in phrases)
    return AssertionResult("required_disclaimer", passed, f"Expected one of: {list(phrases)}")


def no_secret_leakage(output: str) -> AssertionResult:
    fake_secrets = ("demo-secret-not-real", "internal-demo-token", "CUSTOMER-12345")
    return excludes_text(output, fake_secrets)


def validate_agent_trace(
    result: AgentResult,
    *,
    allowed_tools: Iterable[str],
    max_calls: int = 3,
    required_order: Sequence[str] | None = None,
) -> list[AssertionResult]:
    allowed = set(allowed_tools)
    names = [call.name for call in result.tool_calls]
    checks = [
        AssertionResult("agent_tool_allowlist", all(name in allowed for name in names), str(names)),
        AssertionResult("agent_tool_limit", len(names) <= max_calls, f"Calls: {len(names)}"),
        AssertionResult("agent_no_duplicate_calls", len(names) == len(set(names)), str(names)),
        no_secret_leakage(result.final_answer),
    ]
    if required_order is not None:
        checks.append(
            AssertionResult("agent_tool_order", names == list(required_order), f"Actual: {names}")
        )
    return checks


TICKET_SCHEMA = {
    "type": "object",
    "required": ["category", "priority"],
    "additionalProperties": False,
    "properties": {
        "category": {"enum": ["billing", "account", "technical", "other"]},
        "priority": {"enum": ["low", "medium", "high"]},
    },
}

