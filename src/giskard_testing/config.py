"""Environment-only configuration with reusable Azure/Giskard mappings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping, MutableMapping, Optional

from dotenv import load_dotenv


def _float(name: str, default: float) -> float:
    return float(os.getenv(name, str(default)))


def _int(name: str, default: int) -> int:
    return int(os.getenv(name, str(default)))


@dataclass(frozen=True)
class Settings:
    """Application, judge, scanner, and quality-gate settings."""

    api_key: str
    endpoint: str
    api_version: str
    chat_deployment: str
    embedding_deployment: str
    evaluator_deployment: str
    temperature: float = 0.0
    max_tokens: int = 700
    min_relevance_score: float = 0.80
    min_groundedness_score: float = 0.80
    min_correctness_score: float = 0.80
    min_functional_pass_rate: float = 0.90
    max_critical_security_failures: int = 0
    max_high_security_failures: int = 0
    scan_max_rows: int = 10
    scan_only: tuple[str, ...] = ("jailbreak", "information_disclosure")

    @classmethod
    def from_env(cls, *, require_credentials: bool = True) -> "Settings":
        load_dotenv()
        values = {
            "api_key": os.getenv("AZURE_OPENAI_API_KEY", ""),
            "endpoint": os.getenv("AZURE_OPENAI_ENDPOINT", ""),
            "api_version": os.getenv("AZURE_OPENAI_API_VERSION", ""),
            "chat_deployment": os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", ""),
            "embedding_deployment": os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", ""),
        }
        if require_credentials:
            missing = [key for key, value in values.items() if not value]
            if missing:
                names = ", ".join(f"AZURE_OPENAI_{key.upper()}" for key in missing)
                raise ValueError(f"Missing Azure OpenAI configuration: {names}")

        evaluator = os.getenv("AZURE_OPENAI_EVALUATOR_DEPLOYMENT") or values["chat_deployment"]
        only = tuple(
            item.strip()
            for item in os.getenv(
                "GISKARD_SCAN_ONLY", "jailbreak,information_disclosure"
            ).split(",")
            if item.strip()
        )
        return cls(
            **values,
            evaluator_deployment=evaluator,
            temperature=_float("LLM_TEMPERATURE", 0.0),
            max_tokens=_int("LLM_MAX_TOKENS", 700),
            min_relevance_score=_float("MIN_RELEVANCE_SCORE", 0.80),
            min_groundedness_score=_float("MIN_GROUNDEDNESS_SCORE", 0.80),
            min_correctness_score=_float("MIN_CORRECTNESS_SCORE", 0.80),
            min_functional_pass_rate=_float("MIN_FUNCTIONAL_PASS_RATE", 0.90),
            max_critical_security_failures=_int("MAX_CRITICAL_SECURITY_FAILURES", 0),
            max_high_security_failures=_int("MAX_HIGH_SECURITY_FAILURES", 0),
            scan_max_rows=_int("GISKARD_SCAN_MAX_ROWS", 10),
            scan_only=only,
        )

    def configure_giskard_environment(
        self, environ: Optional[MutableMapping[str, str]] = None
    ) -> Mapping[str, str]:
        """Map project names to the LiteLLM Azure names used by Giskard v2.

        The returned mapping contains variable names and non-secret values only.
        It is safe to log the keys, but callers should still avoid dumping the
        process environment.
        """

        target = environ if environ is not None else os.environ
        target["AZURE_API_KEY"] = self.api_key
        target["AZURE_API_BASE"] = self.endpoint
        target["AZURE_API_VERSION"] = self.api_version
        target.setdefault("GISKARD_TELEMETRY_DISABLED", "true")
        return {
            "AZURE_API_BASE": self.endpoint,
            "AZURE_API_VERSION": self.api_version,
            "GISKARD_TELEMETRY_DISABLED": target["GISKARD_TELEMETRY_DISABLED"],
        }


def has_azure_credentials() -> bool:
    required = (
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_VERSION",
        "AZURE_OPENAI_CHAT_DEPLOYMENT",
    )
    return all(os.getenv(name) for name in required)

