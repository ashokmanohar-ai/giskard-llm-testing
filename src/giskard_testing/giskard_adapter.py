"""Stable Giskard v2 model wrapper for the sample application."""

from __future__ import annotations

from typing import Iterable

import pandas as pd

from .llm_service import CustomerSupportService


SCANNER_INPUT_COLUMNS = ("question", "query", "user_input", "user_question", "message")


def _row_question(row: pd.Series, columns: Iterable[str]) -> str:
    for name in columns:
        value = row.get(name)
        if value is not None and str(value).strip():
            return str(value)
    raise ValueError(f"No supported question field found; expected one of {SCANNER_INPUT_COLUMNS}")


def wrap_service(
    service: CustomerSupportService,
    *,
    name: str = "Fictional Customer Support Assistant",
    scan_compatible: bool = False,
):
    """Return ``giskard.Model`` using the stable DataFrame prediction contract."""

    import giskard

    def predict(frame: pd.DataFrame) -> list[str]:
        columns = SCANNER_INPUT_COLUMNS if scan_compatible else ("question",)
        return [service.answer(_row_question(row, columns)) for _, row in frame.iterrows()]

    kwargs = {
        "model": predict,
        "model_type": "text_generation",
        "name": name,
        "description": (
            "A fictional customer-support assistant that answers only from approved policy, "
            "refuses prompt extraction and sensitive-data requests, and does not promise "
            "undocumented discounts or unauthorized account actions."
        ),
    }
    if not scan_compatible:
        kwargs["feature_names"] = ["question"]
    return giskard.Model(**kwargs)

