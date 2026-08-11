# Security policy

## Reporting

Do not open a public issue containing credentials, real customer data, confidential prompts, exploitable production endpoints, or sensitive scan output. Use the repository owner's private security-reporting channel where available.

## Demonstration safety

This project contains only fictional policies, fake tools, synthetic datasets, and fake values. The sample agent has no external side effects. Replace every fixture with organization-approved data handling before production use.

## Secrets

- Keep `.env` untracked.
- Use GitHub Secrets in Actions.
- Never print keys or dump the complete environment.
- Rotate any credential that is accidentally committed or placed in a report.
- Do not put real secrets into leakage tests.

## Reports and providers

LLM-assisted evaluation may transmit dataset content, model output, and application description to Azure OpenAI through the configured resource. Review provider logging, geography, retention, network, and compliance controls. Scan and evaluation reports can contain sensitive prompts and outputs; store them with access controls and minimum retention.

## Supported versions

The repository pins the latest stable Giskard v2 release verified in `docs/API_COMPATIBILITY.md`. Dependabot proposes dependency changes, but major/pre-release migration requires manual API and security review.

