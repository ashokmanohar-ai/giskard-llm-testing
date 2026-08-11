"""Run a cost-bounded native Giskard scan and generate regression tests."""

from __future__ import annotations

import argparse
from pathlib import Path

from giskard_testing.azure_openai_client import AzureOpenAIClient
from giskard_testing.config import Settings
from giskard_testing.datasets import load_records
from giskard_testing.llm_service import CustomerSupportService
from giskard_testing.reports import write_json
from giskard_testing.scanner import SUPPORTED_SCAN_TAGS, run_vulnerability_scan, summarize_scan


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scoped", action="store_true", help="Use configured detector subset")
    parser.add_argument("--no-generate-suite", action="store_true")
    args = parser.parse_args()

    settings = Settings.from_env()
    service = CustomerSupportService(AzureOpenAIClient(settings))
    records = [
        {"question": row["input"]}
        for row in load_records(ROOT / "datasets" / "security_tests.json")
    ]
    only = settings.scan_only if args.scoped else tuple(sorted(SUPPORTED_SCAN_TAGS))
    scan_result, _, _ = run_vulnerability_scan(
        service=service,
        settings=settings,
        seed_records=records,
        output_html=ROOT / "reports" / "security_report.html",
        only=only,
        generate_suite=not args.no_generate_suite,
    )
    summary = summarize_scan(scan_result)
    write_json(ROOT / "reports" / "security_findings.json", summary.to_dict())
    print(f"Security scan complete: {summary.to_dict()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
