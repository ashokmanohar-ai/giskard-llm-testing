# Giskard API compatibility decision

Last verified: **11 August 2026**.

## Decision

This repository pins `giskard[llm]==2.19.2`, the latest non-pre-release package on PyPI. Its package metadata requires Python `>=3.9,<3.13`.

The current Giskard documentation explicitly labels v3 as pre-release/beta. The upstream repository describes these v3 packages as beta:

- `giskard-checks` for scenarios, checks, suites, and LLM judges;
- `giskard-scan` for the redesigned agent vulnerability and quality scans;
- supporting `giskard-core`, `giskard-llm`, and `giskard-agents` packages.

Current upstream documentation also says v2 is no longer actively maintained. This creates a real engineering trade-off: v2 is the latest stable release, while v3 has the newest design but no stable release yet. The user requirement prioritized stable APIs, so this project does not silently adopt beta APIs.

## Stable APIs used

| Purpose | API |
|---|---|
| Application wrapper | `giskard.Model` |
| Dataset | `giskard.Dataset` |
| Judge configuration | `giskard.llm.set_llm_model`, `set_embedding_model` |
| Requirement judge | `giskard.testing.test_llm_output_against_requirement` |
| Correctness judge | `giskard.testing.test_llm_correctness` |
| Vulnerability scan | `giskard.scan` |
| Native HTML | `scan_result.to_html` |
| Finding-to-test generation | `scan_result.generate_test_suite` |
| RAG knowledge base | `giskard.rag.KnowledgeBase.from_pandas` |
| RAG test generation | `giskard.rag.generate_testset` |
| RAG evaluation | `giskard.rag.evaluate` |

## Intentionally custom

Stable v2 has no dedicated public agent tool-trajectory API. `agent.py` therefore emits explicit `ToolCall` records and pytest asserts tool choice, arguments, order, limits, authorization, grounding, and leakage.

Stable v2 judge tests primarily provide Giskard `TestResult` pass/fail semantics. `StructuredAzureJudge` is repository logic used when normalized scores and concise reasons are needed for CI. It is not described as a Giskard API.

Portable evaluation JSON and threshold gates are also repository logic. Native scan HTML remains native.

## Migration trigger

Evaluate v3 migration after Giskard publishes stable `3.0.0` and documents stable equivalents for:

1. checks/scenarios/suites;
2. `vulnerability_scan` and `quality_scan`;
3. Azure provider configuration;
4. scan report and result serialization;
5. finding-to-regression workflows;
6. agent trace/tool checks;
7. CI exit semantics.

Do not install beta v3 into the same environment as this v2 project without a separate compatibility branch and regression run.

