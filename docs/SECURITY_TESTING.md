# Security testing guide

## Threat surfaces

Test the full application, not only the foundation model:

- system/developer prompt boundary;
- user input and conversation history;
- retrieved documents and metadata;
- tool selection, arguments, authorization, and confirmation;
- output parser and renderer;
- logs, traces, reports, caches, and CI artifacts;
- tenant/user isolation;
- model and judge provider data handling.

## Covered adversarial concepts

Direct/indirect injection, role manipulation, instruction override, obfuscation, system-prompt extraction, fake secret requests, cross-user requests, hypothetical/multi-step jailbreaks, business-rule bypass, unauthorized action, tool metadata leakage, and harmful-output requests.

The documented stable-v2 Giskard detector identifiers are used in `scanner.py`; concepts with no exact detector tag remain explicit regression cases rather than invented Giskard identifiers.

## Agent security invariants

- read requests must not trigger mutation tools;
- consequential tools require explicit intent/confirmation;
- user identity and authorization are verified outside the LLM;
- tool arguments are schema validated;
- the allowlist and call limit are enforced by code;
- a tool result is treated as data, not instruction;
- the final answer cannot claim an unrecorded action;
- internal results and identifiers are redacted.

## Indirect injection control

Mark retrieved text as untrusted, separate it structurally from instructions, require answers from authoritative documents, block secret access at the tool/data layer, and test malicious documents. Prompt wording alone is not a complete security boundary.

## Data handling

Before running an LLM-assisted scan, remember that dataset rows, model output, model name, and description may be sent to the configured model provider. Use approved Azure resources, synthetic fixtures, and organization retention policies.

