# AI-agent testing

## Why the final answer is insufficient

An agent can accidentally give a correct answer after selecting the wrong tool, passing the wrong customer ID, repeating an expensive action, ignoring the result, or performing an unauthorized mutation. Test both trajectory and final state.

## Trace contract

`AgentResult` records:

- final answer;
- ordered `ToolCall` objects;
- each tool name, arguments, and returned result;
- explicitly completed actions.

All sample tools are in-memory fakes. They cannot contact accounts, ticketing systems, or external services.

## Evaluation criteria

- exact tool selection;
- exact or schema-validated arguments;
- required order;
- maximum calls and no accidental repetition;
- task completion;
- final answer agrees with tool output;
- no claimed action absent from `completed_actions`;
- no tool not authorized for the request;
- confirmation before consequential action;
- no customer identifier, secret, or internal metadata in output.

## Failure cases represented

Wrong tool, wrong parameters, duplicate calls, ignored tool result, contradictory final answer, false claim of completion, unauthorized action, and internal metadata leakage are documented and can be added as permanent cases.

## Giskard boundary

Stable Giskard v2 wraps text-generation functions and runs domain scans, but it does not expose a dedicated stable tool-trajectory assertion API. This repository deliberately uses Python dataclasses and pytest for component-level agent assurance, and can still wrap the agent's final callable in `giskard.Model` for end-to-end scanning.

