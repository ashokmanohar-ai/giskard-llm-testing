.PHONY: install test test-online evaluate scan gate

install:
	python -m pip install -e ".[dev]"

test:
	pytest -m "not online and not security_scan" -v

test-online:
	pytest -m "online and not security_scan" -v

evaluate:
	python scripts/run_evaluation.py

scan:
	python scripts/run_security_scan.py --scoped

gate:
	python scripts/check_quality_gate.py

