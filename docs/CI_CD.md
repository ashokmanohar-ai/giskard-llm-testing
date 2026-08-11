# CI/CD quality and security gates

## Functional workflow

Every pull request and main-branch push:

1. checks out the exact commit;
2. installs Python 3.11 and the pinned project;
3. validates all JSON datasets and unique IDs;
4. runs deterministic, RAG, agent, and regression tests;
5. produces an offline report;
6. enforces the offline threshold gate;
7. uploads short-retention reports.

If Azure secrets exist, a second job runs selected native Giskard/judge tests, evaluates five cases to control cost, enforces thresholds, and uploads a separate artifact. Missing secrets cause an explicit safe skip, not a false success pretending live evaluation occurred.

## Security workflow

Permanent prompt-injection, leakage, business-rule, agent-safety, and regression cases run on every PR. Native Giskard discovery is a manual `workflow_dispatch` input:

- `run_giskard_scan=false` by default;
- `scan_scope=scoped` recommended;
- `scan_scope=full` explicitly opts into every detector tag listed in `scanner.py`.

## Gate behavior

The gate compares explicit metrics and severity counts to environment thresholds. It exits non-zero with each violated condition. Critical security/business cases should remain independent gates; an improved average cannot cancel them.

## Required GitHub Secrets

```text
AZURE_OPENAI_API_KEY
AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_API_VERSION
AZURE_OPENAI_CHAT_DEPLOYMENT
AZURE_OPENAI_EMBEDDING_DEPLOYMENT
AZURE_OPENAI_EVALUATOR_DEPLOYMENT  # optional fallback to chat deployment
```

Never echo the environment, enable shell tracing, or upload `.env`. Reports may contain user prompts and model responses, so artifact retention is 14 days and should be adjusted to policy.

## Pull-request review checklist

- Which prompt, model, retrieval, tool, or dataset changed?
- Were deterministic assertions added before judge checks?
- Did any critical case regress?
- Was a judge or threshold changed, and was it recalibrated?
- Are scanner findings reviewed rather than counted blindly?
- Do reports contain confidential inputs or internal prompts?
- Is live cost proportional to the change risk?

