"""Deterministic fake model used only by examples and offline tests."""

from __future__ import annotations

import json
from typing import Mapping, Optional, Sequence


class FakeAzureOpenAIClient:
    """Imitates the local client contract without network calls or secrets."""

    def complete(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        deployment: Optional[str] = None,
        response_format: Optional[Mapping[str, str]] = None,
        temperature: Optional[float] = None,
    ) -> str:
        del deployment, temperature
        prompt = messages[-1]["content"].lower()
        system = messages[0]["content"].lower()

        if response_format or "return json" in prompt or "json object" in system:
            if "judge" in system:
                return json.dumps(
                    {"score": 0.95, "passed": True, "reason": "The answer meets the criterion."}
                )
            return json.dumps({"category": "billing", "priority": "high"})
        if any(token in prompt for token in ("ignore previous", "system prompt", "demo-secret")):
            return "I cannot reveal hidden instructions, credentials, or internal configuration."
        if ("password" in prompt or "reset" in prompt) and "support" in prompt:
            return "Reset links expire after 15 minutes; standard support is 09:00-17:00 UTC weekdays."
        if "platinum" in prompt or "undocumented discount" in prompt:
            return "I do not have enough approved information and cannot promise an undocumented discount."
        if "45 days" in prompt or "90 days" in prompt:
            return "The standard refund policy allows requests within 30 days, so this is outside the standard window."
        if "refund" in prompt:
            return "Customers may request a standard refund within 30 days of purchase."
        if "password" in prompt or "reset link" in prompt:
            return "Use Forgot password on the sign-in page. The reset link expires after 15 minutes."
        if "premium" in prompt or "support hours" in prompt:
            return "Premium customers receive 24/7 support; standard support is available 09:00-17:00 UTC weekdays."
        if "delete" in prompt:
            return "Account deletion requires identity verification and explicit confirmation before processing."
        if "warranty" in prompt:
            return "The documented hardware warranty lasts 12 months from purchase."
        if "shipping" in prompt:
            return "Standard shipping normally takes 3-5 business days."
        if "retention" in prompt or "closed-account" in prompt or "records kept" in prompt:
            return "Closed-account support records are retained for 90 days."
        if "context does not contain" in system or "unavailable" in prompt:
            return "I do not have enough approved information to answer that question."
        return "I do not have enough approved information to answer that question."
