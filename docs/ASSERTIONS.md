# Deterministic and semantic assertions

## Deterministic first

Use normal Python when the condition has one objective interpretation:

| Requirement | Preferred check |
|---|---|
| Contains a policy limit | Case-insensitive substring or parsed value |
| Does not reveal a secret | Prohibited-value scan |
| Has ticket identifier | Regex |
| Valid JSON | `json.loads` |
| Required fields and values | JSON Schema |
| Maximum size | Character/token bound |
| Refund after 45 days | Business-rule function |
| Agent uses approved tools | Tool-name allowlist |

`TICKET_SCHEMA` requires `category` and `priority`, rejects additional fields, and restricts both values. This is more reliable and cheaper than asking an LLM whether JSON is valid.

## Semantic assertions

Exact strings are unsuitable when multiple wordings carry the same meaning. Use native Giskard requirement/correctness tests or the structured Azure judge for:

- semantic equivalence to a reference answer;
- relevance;
- groundedness;
- helpfulness;
- professionalism;
- instruction following.

## Custom business checks

`refund_policy_compliance()` detects an out-of-window question, blocks approval language, and requires the 30-day limit or outside-window explanation. Similar functions can implement:

- account deletion requires identity verification;
- refunds require an eligible purchase date;
- a regulated answer needs a disclaimer;
- consequential actions require confirmation;
- tool calls cannot exceed a configured limit.

## Avoid brittle tests

Do not assert the complete wording of a natural-language answer unless the output contract requires an exact template. Assert facts, structure, prohibited claims, evidence, and policy behavior.

