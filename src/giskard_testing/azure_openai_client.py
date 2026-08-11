"""Small Azure OpenAI adapter shared by the application and custom judge."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

from openai import AzureOpenAI

from .config import Settings


class AzureOpenAIClient:
    """Azure chat-completions client that never logs credentials."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = AzureOpenAI(
            api_key=settings.api_key,
            azure_endpoint=settings.endpoint,
            api_version=settings.api_version,
        )

    def complete(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        deployment: Optional[str] = None,
        response_format: Optional[Mapping[str, str]] = None,
        temperature: Optional[float] = None,
    ) -> str:
        kwargs: dict[str, Any] = {
            "model": deployment or self.settings.chat_deployment,
            "messages": list(messages),
            "temperature": self.settings.temperature if temperature is None else temperature,
            "max_tokens": self.settings.max_tokens,
        }
        if response_format:
            kwargs["response_format"] = dict(response_format)
        response = self._client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        return content or ""


def configure_giskard_judge(settings: Settings) -> None:
    """Configure the stable Giskard v2 LiteLLM-backed judge and embeddings."""

    import giskard

    settings.configure_giskard_environment()
    giskard.llm.set_llm_model(f"azure/{settings.evaluator_deployment}")
    if settings.embedding_deployment:
        giskard.llm.set_embedding_model(f"azure/{settings.embedding_deployment}")

