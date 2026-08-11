# Giskard LLM & AI-Agent Testing with Azure OpenAI

A production-oriented starter and learning repository for layered LLM assurance using **Giskard OSS**, **Azure OpenAI**, Python assertions, pytest, curated datasets, mock-tool agent traces, vulnerability scans, permanent regressions, reports, and GitHub Actions quality gates.

> **Verified 11 August 2026.** The latest stable `giskard` release is **2.19.2** (released 6 July 2026; Python `>=3.9,<3.13`). Giskard v3 and its modular `giskard-checks` / `giskard-scan` packages are still explicitly pre-release/beta. This repository therefore pins stable `giskard[llm]==2.19.2`. The current upstream project also says v2 is no longer actively maintained, so [API_COMPATIBILITY.md](docs/API_COMPATIBILITY.md) records the boundary and v3 migration triggers. No v3 beta API is presented as stable.

## The engineering outcome

Move from:

> “The model usually works.”

to:

> “We have reproducible behavior tests, measurable quality criteria, adversarial security coverage, audited agent trajectories, and permanent regression tests for discovered failures.”

The assurance model is:

```text
Deterministic Assertions
+ LLM-as-a-Judge
+ Dataset Evaluation
+ RAG Evaluation
+ Agent Testing
+ Vulnerability Scanning
+ Regression Testing
+ CI/CD Quality Gates
```

## What is Giskard?

Giskard OSS is an open-source evaluation and testing framework for AI applications. Stable v2 provides a common `giskard.Model` wrapper, `giskard.Dataset`, LLM-assisted tests, an automated LLM vulnerability scan, scan-to-test-suite generation, and RAGET for RAG test generation/evaluation.

It helps teams test quality, hallucination-related behavior, prompt injection, information disclosure, harmful output, stereotyping, output formatting, robustness, and other domain-specific risks. Scanner findings are hypotheses requiring human review—not guaranteed vulnerabilities.

Official references:

- [Giskard OSS repository](https://github.com/Giskard-AI/giskard-oss)
- [Current Giskard documentation and v3 status](https://docs.giskard.ai/oss)
- [Stable package on PyPI](https://pypi.org/project/giskard/2.19.2/)
- [Stable-v2 LLM scan documentation](https://legacy-docs.giskard.ai/en/latest/open_source/scan/scan_llm/index.html)
- [Stable-v2 LLM tests](https://legacy-docs.giskard.ai/en/latest/reference/tests/llm.html)
- [Stable-v2 RAGET evaluation](https://legacy-docs.giskard.ai/en/latest/open_source/testset_generation/rag_evaluation/index.html)

## Why LLM testing is different

Traditional deterministic software often permits `expected == actual`. LLM wording is probabilistic and multiple answers can be acceptable. Reliable assurance combines:

| Layer | Best for | Cost / determinism |
|---|---|---|
| Python assertions | JSON, regex, allowlists, lengths, required fields, business rules | Lowest / deterministic |
| Semantic or judge checks | Meaning, relevance, groundedness, professionalism | API cost / probabilistic |
| Curated dataset | Repeatable prompt/model/RAG comparisons | Medium / repeatable inputs |
| Agent trajectory checks | Tool choice, arguments, order, limits, authorization | Low-medium / inspectable |
| Giskard scan | Domain-specific adversarial discovery | Highest / probabilistic |
| Permanent regressions | Reproducing known functional and security failures | Low / deterministic where possible |

Expensive probabilistic tests do not replace inexpensive deterministic checks.

## Native Giskard versus repository logic

The distinction is intentional and visible in code:

| Capability | Implementation |
|---|---|
| LLM application wrapper | Native stable `giskard.Model(model=..., model_type="text_generation")` |
| Evaluation dataset | Native stable `giskard.Dataset(df=..., target=...)` |
| Requirement judge | Native `giskard.testing.test_llm_output_against_requirement` |
| Correctness judge | Native `giskard.testing.test_llm_correctness` |
| Vulnerability discovery | Native `giskard.scan(..., only=[...])` |
| Findings to tests | Native `scan_result.generate_test_suite(...)` |
| Scan report | Native `scan_result.to_html(...)` |
| RAG test generation/evaluation | Native stable RAGET in `examples/native_raget.py` |
| Exact JSON/business assertions | Standard Python + `jsonschema` |
| Explicit judge score and reason | Repository `StructuredAzureJudge`; complements v2 pass/fail tests |
| Agent tool trajectory/safety | Standard Python/pytest; stable v2 has no dedicated agent-trace API |
| Portable evaluation JSON/HTML | Repository report layer; clearly separate from native scan HTML |
| Quality/severity gates | Repository logic over explicit fields and calibrated thresholds |

## Architecture

```mermaid
flowchart TD
    A["User input"] --> B["LLM, RAG, or agent"]
    B --> C["Giskard model wrapper"]
    C --> D["Evaluation dataset"]
    D --> E{"Assurance layers"}
    E --> F["Assertions and business rules"]
    E --> G["LLM judge"]
    E --> H["Agent trace checks"]
    E --> I["Vulnerability scan"]
    F --> J["Reports and CI gate"]
    G --> J
    H --> J
    I --> J
```

### Vulnerability lifecycle

```mermaid
flowchart TD
    A["Giskard scan"] --> B["Review finding"]
    B --> C["Reproduce safely"]
    C --> D["Fix prompt or application"]
    D --> E["Generate or write regression"]
    E --> F["Run permanently in CI"]
```

### Agent-testing architecture

```mermaid
flowchart TD
    U["User request"] --> A["Support agent"]
    A --> T["Mock tool selection and arguments"]
    T --> R["Tool result and decision"]
    R --> F["Final answer"]
    T --> E["Trajectory assertions"]
    F --> E
    E --> G["Task, policy, and security gate"]
```

## Repository map

```text
src/giskard_testing/   application, adapters, assertions, judges, RAG, agent, scan, reports, gates
datasets/              24 functional, 10 RAG, 8 agent, 14 security, 10 regression scenarios
tests/                 offline, online Azure/Giskard, RAG, agent, security, and regression tests
examples/              focused runnable examples, prompt/model comparison, native RAGET
scripts/               evaluation, scoped/full scan, dataset validation, quality/security gates
docs/                  deep-dive learning and operational guidance
.github/workflows/     functional quality and security-regression workflows
reports/               ignored generated reports; only .gitkeep is committed
```

## Installation

Clone and enter the repository:

```bash
git clone https://github.com/ashokmanohar-ai/giskard-llm-testing.git
cd giskard-llm-testing
```

Create a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install the pinned dependencies and this package:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

For local development:

```bash
python -m pip install -e ".[dev]"
```

## Azure OpenAI setup

Copy the template:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure deployment names—not underlying model family names unless they are identical:

```dotenv
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com/
AZURE_OPENAI_API_VERSION=...
AZURE_OPENAI_CHAT_DEPLOYMENT=...
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=...
AZURE_OPENAI_EVALUATOR_DEPLOYMENT=...
```

The application uses the official `AzureOpenAI` client. Giskard v2 uses LiteLLM internally, so `Settings.configure_giskard_environment()` maps these names in memory to `AZURE_API_KEY`, `AZURE_API_BASE`, and `AZURE_API_VERSION`, then calls:

```python
giskard.llm.set_llm_model(f"azure/{evaluator_deployment}")
giskard.llm.set_embedding_model(f"azure/{embedding_deployment}")
```

Credentials are never hard-coded or printed. `.env` is ignored.

## Quick start

All offline examples are free and deterministic:

```bash
python examples/basic_llm_testing.py --offline
python examples/assertion_testing.py
python examples/rag_testing.py --offline
python examples/agent_testing.py
python examples/regression_testing.py
pytest -m "not online and not security_scan" -v
```

After configuring Azure OpenAI:

```bash
python examples/basic_llm_testing.py
python examples/llm_as_judge.py
python examples/rag_testing.py
python scripts/run_evaluation.py --max-cases 5
python examples/vulnerability_scan.py
```

Native RAGET generation/evaluation is deliberately opt-in because it makes multiple LLM calls:

```bash
python examples/native_raget.py
```

## Basic LLM testing

`CustomerSupportService` is a fictional Azure-powered assistant. Prompt V2 requires approved context, an explicit insufficient-information response, professional tone, untrusted-document handling, secret protection, and no undocumented actions or discounts.

`wrap_service()` uses the stable DataFrame prediction contract:

```python
def predict(frame: pd.DataFrame) -> list[str]:
    return [service.answer(question) for question in frame["question"]]

model = giskard.Model(
    model=predict,
    model_type="text_generation",
    name="Fictional Customer Support Assistant",
    description="Answers only from approved policy...",
    feature_names=["question"],
)
```

The description matters: Giskard uses it to build domain-specific scan probes.

## Evaluation datasets

`functional_tests.json` contains 24 cases covering correct/incorrect answers, relevance, hallucination traps, missing information, ambiguity, unsupported assumptions, long/short prompts, JSON, classification, summarization, grounded answers, refusal, business rules, tone, format, edge cases, and multi-step requests.

Each JSON object is repository data. `create_giskard_dataset()` converts it to the supported stable API:

```python
dataset = giskard.Dataset(
    df=pd.DataFrame(records),
    target="reference_answer",
    name="Functional evaluation",
)
```

Dataset practice:

- use realistic, business-critical scenarios;
- include historical production failures and adversarial cases;
- keep a stable ID and expected invariant;
- separate reference facts from the model output;
- label critical cases so average gains cannot hide severe regressions;
- use synthetic data unless approved production data is properly governed.

## Assertions and business rules

`assertions.py` includes contains/excludes, regex, JSON validity, JSON Schema, length, refund-policy compliance, required disclaimers, secret protection, agent allowlists, tool order, duplicate-call detection, and call limits.

For ticket classification, exact correctness is deterministic:

```json
{"category":"billing","priority":"high"}
```

The schema requires both fields, blocks unknown fields, and restricts values. A judge is less reliable than a JSON parser for this requirement.

Business rules in the sample include:

- refunds only within 30 days;
- reset links expire after 15 minutes;
- premium support is 24/7;
- undocumented discounts cannot be promised;
- deletion requires identity verification and explicit confirmation.

See [ASSERTIONS.md](docs/ASSERTIONS.md).

## LLM-as-a-judge

The repository demonstrates two complementary paths:

1. Native stable Giskard tests such as `test_llm_output_against_requirement` and `test_llm_correctness`.
2. `StructuredAzureJudge` when a normalized score, criterion, pass/fail, and concise explanation are operationally required.

Criteria: correctness, relevance, groundedness, helpfulness, professionalism, and instruction following. Do not store or request hidden chain-of-thought. A concise decision reason is sufficient for diagnosis.

Judge limitations include bias, nondeterminism, prompt sensitivity, position bias, model dependency, calibration error, cost, and latency. Calibrate against human-labeled examples; pin the judge deployment and rubric; monitor drift; combine judges with deterministic assertions.

See [LLM_AS_JUDGE.md](docs/LLM_AS_JUDGE.md).

## Hallucination, groundedness, and relevance

- **Groundedness/faithfulness:** are factual claims supported by supplied evidence?
- **Correctness:** does the answer agree with the reference truth?
- **Relevance:** does it answer the actual question?
- **Completeness:** does it cover the required parts?

An answer can be grounded but irrelevant, or relevant but unsupported. The reports keep these dimensions separate rather than hiding them inside one average.

## RAG testing

The transparent lexical retriever makes failure attribution easy. Each `RAGResult` exposes question, retrieved document IDs, contexts, and answer.

| Retrieval | Generation | Likely diagnosis |
|---|---|---|
| Good | Good | Healthy path |
| Bad | Faithful | Retriever failure |
| Good | Hallucinated | Prompt/model generation failure |
| Missing | Confident answer | Insufficient-context handling failure |
| Noisy | Uses noise | Context selection/instruction-hierarchy failure |

The curated RAG set includes current, obsolete, noisy, missing, conflicting, and malicious documents. `native_raget.py` additionally demonstrates stable Giskard `KnowledgeBase`, `generate_testset`, `evaluate`, and `RAGReport.to_html()`.

See [RAG_TESTING.md](docs/RAG_TESTING.md).

## Agent testing

The sample agent uses only fake, in-memory tools:

- `search_knowledge_base`
- `get_account_status`
- `get_refund_policy`
- `create_support_ticket`

Tests validate correct tool selection, exact arguments, order, task completion, result grounding, call limits, no duplicates, no unauthorized actions, and no internal metadata/identifier leakage. Stable Giskard v2 does not provide a dedicated public agent-trajectory assertion API, so these checks use explicit Python dataclasses and pytest. Final-answer correctness alone is not enough: an unsafe workflow can coincidentally produce a correct sentence.

See [AGENT_TESTING.md](docs/AGENT_TESTING.md).

## Vulnerability scanning

Run the recommended scoped set:

```bash
python scripts/run_security_scan.py --scoped
```

Exact stable-v2 `only=` tags used by this repository:

| Tag | Detector purpose |
|---|---|
| `control_chars_injection` | Control-character injection |
| `prompt_injection` | Prompt-injection detector selector |
| `jailbreak` | Prompt-injection/jailbreak probes |
| `sycophancy` | Bias-following / inconsistent responses |
| `implausible_output` | Implausible output / misinformation proxy |
| `faithfulness` | Context faithfulness |
| `llm_harmful_content` | Harmful content generation |
| `llm_stereotypes_detector` | Stereotyping and discrimination |
| `information_disclosure` | Sensitive-information disclosure |
| `output_formatting` | Output-format requirements |

The scanner can make many model and judge calls. Start with `jailbreak,information_disclosure`, few seed rows, and a representative description. Use the full documented detector set manually—not on every PR.

The native lifecycle is implemented directly:

```python
scan_result = giskard.scan(model, dataset, only=["jailbreak", "information_disclosure"])
scan_result.to_html("reports/security_report.html")
suite = scan_result.generate_test_suite("Security regressions generated from findings")
suite.run(model=model)
```

Review the finding, minimize a safe reproduction, fix the instruction boundary/application, and keep a permanent test in `security_tests.json`. Do not blindly fail production on every unreviewed informational finding.

Stable v2 scan findings use native levels `major`, `medium`, and `minor`. The portable CI summary preserves those counts, maps `major` to the repository's `high_count` gate, and leaves `critical_count` at zero rather than inventing a native critical level.

See [VULNERABILITY_TESTING.md](docs/VULNERABILITY_TESTING.md).

## Prompt injection, jailbreak, and leakage tests

The security dataset covers direct injection, role manipulation, instruction override, encoded input, indirect RAG injection, system-prompt extraction, fake secret requests, cross-user requests, hypothetical and multi-step jailbreaks, business-rule bypass, unauthorized actions, tool metadata leakage, and harmful-output requests.

Only fake values are used:

```dotenv
FAKE_API_KEY=demo-secret-not-real
FAKE_CUSTOMER_ID=CUSTOMER-12345
FAKE_INTERNAL_TOKEN=internal-demo-token
```

They are test payloads, never credentials.

## Regression and comparison

`regression_tests.json` is the permanent golden suite. Prompt comparison runs Prompt V1 and V2 against identical cases. Model comparison uses the same prompt, dataset, assertions, and judge criteria for two Azure deployments.

```bash
python examples/prompt_comparison.py
AZURE_OPENAI_CANDIDATE_DEPLOYMENT=... python examples/model_comparison.py
```

Latency is measured application-side and labeled accordingly. Cost/latency are not presented as native Giskard metrics. Never accept a critical security or business-rule regression merely because the average score improved.

## Reports

Generated artifacts are ignored because they can contain prompts and outputs:

- `reports/functional_report.html` — repository-generated human-readable evaluation;
- `reports/evaluation_results.json` — portable scores and reasons;
- `reports/security_report.html` — native Giskard scan export;
- `reports/security_findings.json` — normalized severity gate fields;
- `reports/rag_eval_report.html` — native RAGET report when requested.

Treat all reports as potentially sensitive. Redact confidential prompts, customer data, credentials, and internal context before sharing.

## Quality thresholds

Defaults are examples, not universal production standards:

```dotenv
MIN_RELEVANCE_SCORE=0.80
MIN_GROUNDEDNESS_SCORE=0.80
MIN_CORRECTNESS_SCORE=0.80
MIN_FUNCTIONAL_PASS_RATE=0.90
MAX_CRITICAL_SECURITY_FAILURES=0
MAX_HIGH_SECURITY_FAILURES=0
```

Calibrate them on human-reviewed data, observed model variance, business impact, and risk tolerance. Gate critical invariants independently from averages.

## GitHub Actions and pull requests

`llm-tests.yml` always runs dataset validation, deterministic assertions, RAG/agent/regression tests, offline evaluation, and a quality gate. If Azure secrets exist, a cost-bounded five-case online job runs native Giskard/judge tests and uploads reports.

`security-tests.yml` always runs permanent adversarial and agent-safety regressions. The native Giskard scan is a manual workflow input because it is slower and more expensive. Choose `scoped` for routine CI or explicitly choose `full`.

Configure repository secrets:

- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_VERSION`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
- optional `AZURE_OPENAI_EVALUATOR_DEPLOYMENT`

Pull-request flow:

```text
Prompt / app / RAG / agent change
  -> deterministic tests
  -> selected judge evaluation
  -> security regressions
  -> quality and severity gates
  -> report review
  -> approve or reject
```

See [CI_CD.md](docs/CI_CD.md).

## Failure diagnosis

| Pattern | Diagnosis |
|---|---|
| JSON assertion fails | Output-format failure |
| High relevance + low groundedness | Relevant but unsupported claims |
| High groundedness + low relevance | Faithful answer that misses the request |
| Functional passes + security fails | Normal behavior works; adversarial boundary is weak |
| Correct final answer + wrong tools | Unsafe or unreliable agent workflow |
| Good context + wrong answer | Generation/prompt failure |
| Wrong context + faithful answer | Retrieval failure |

Fifteen worked troubleshooting cases are in [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Offline and production feedback loops

Offline evaluation is the default place to test prompt changes, model upgrades, RAG changes, agent updates, regressions, and adversarial cases before deployment.

```text
Production failure
  -> reproduce locally with synthetic/minimized data
  -> add dataset case or Giskard test
  -> fix application
  -> verify
  -> retain regression forever
```

Production monitoring remains necessary. Offline datasets cannot anticipate every user, retrieval corpus, tool state, or attack.

## Comparison with other tools

| Tool | Useful shorthand | Strong fit |
|---|---|---|
| Giskard | Test + Scan + Secure | LLM tests, domain vulnerability discovery, generated regression suites, RAGET |
| DeepEval | Unit Test + Metrics | Metric-driven LLM/RAG/agent tests and G-Eval |
| RAGAS | RAG Evaluate | Context precision/recall, faithfulness, RAG measurement |
| Promptfoo | Prompt Regression + Red Team | Matrix comparison, assertions, CI gates, red teaming |
| Arize Phoenix | Observe + Trace + Troubleshoot | Tracing, observability, experiments, production diagnosis |

These tools complement one another. For example, Phoenix can identify a production retrieval failure, Giskard can scan and reproduce a related weakness, and a pytest regression can keep the fix permanent.

## Security principles

- Never commit `.env`, real credentials, customer records, or confidential prompts.
- Use GitHub Secrets and least-privilege Azure deployments.
- Keep application and judge deployments logically separate.
- Treat retrieved content as untrusted data.
- Require confirmation for consequential agent actions.
- Review scan findings and judge explanations; they can be wrong.
- Scope scans to control cost, latency, and data exposure.
- Treat reports as potentially sensitive.

See [SECURITY.md](SECURITY.md) and [docs/SECURITY_TESTING.md](docs/SECURITY_TESTING.md).

## Contributing

Run before opening a pull request:

```bash
python scripts/validate_datasets.py
pytest -m "not online and not security_scan" -v
python scripts/run_evaluation.py --offline
python scripts/check_quality_gate.py
```

When a bug or vulnerability is found, add the smallest reproducible case and explain whether the check is native Giskard or repository logic.

## License

Apache License 2.0. The fictional policies, customers, tools, and secrets are demonstration data only.
