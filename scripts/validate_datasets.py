"""Cheap CI validation that never calls an LLM."""

from pathlib import Path

from giskard_testing.datasets import load_records


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "functional_tests.json",
    "rag_tests.json",
    "agent_tests.json",
    "security_tests.json",
    "regression_tests.json",
    "knowledge_base.json",
)


def main() -> int:
    for name in FILES:
        records = load_records(ROOT / "datasets" / name)
        ids = [row["id"] for row in records]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate ids in {name}")
        print(f"{name}: {len(records)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

