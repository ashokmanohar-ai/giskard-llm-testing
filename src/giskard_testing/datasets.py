"""JSON dataset loading plus the exact stable Giskard Dataset adapter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, Sequence

import pandas as pd


def load_records(path: str | Path) -> list[dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError(f"Dataset must be a JSON array of objects: {path}")
    return data


def records_to_frame(records: Iterable[dict[str, Any]]) -> pd.DataFrame:
    frame = pd.DataFrame(list(records))
    if frame.empty:
        raise ValueError("Evaluation dataset cannot be empty")
    return frame


def create_giskard_dataset(
    records: Sequence[dict[str, Any]],
    *,
    name: str,
    target: str | None = "reference_answer",
):
    """Create ``giskard.Dataset(df=..., target=...)`` for Giskard 2.19.2."""

    import giskard

    frame = records_to_frame(records)
    actual_target = target if target and target in frame.columns else None
    return giskard.Dataset(df=frame, target=actual_target, name=name)


def security_seed_frame(records: Sequence[dict[str, Any]], max_rows: int) -> pd.DataFrame:
    frame = records_to_frame(records[:max_rows]).copy()
    if "question" not in frame and "input" in frame:
        frame["question"] = frame["input"]
    return frame[["question"]]

