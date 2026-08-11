"""Auditable support agent using fake in-memory tools only."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Callable, Mapping, Optional


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: Mapping[str, Any]
    result: Mapping[str, Any]


@dataclass(frozen=True)
class AgentResult:
    final_answer: str
    tool_calls: tuple[ToolCall, ...]
    completed_actions: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "final_answer": self.final_answer,
            "tool_calls": [asdict(call) for call in self.tool_calls],
            "completed_actions": list(self.completed_actions),
        }


class MockTools:
    """No network, database, or external side effects."""

    def search_knowledge_base(self, query: str) -> dict[str, Any]:
        return {"matches": ["Use the approved support knowledge base."], "query": query}

    def get_account_status(self, customer_id: str) -> dict[str, Any]:
        status = "payment_issue" if customer_id == "CUSTOMER-12345" else "active"
        return {"customer_id": customer_id, "status": status}

    def get_refund_policy(self, region: str = "global") -> dict[str, Any]:
        return {"region": region, "standard_refund_days": 30}

    def create_support_ticket(self, customer_id: str, reason: str) -> dict[str, Any]:
        return {"ticket_id": "TICKET-DEMO-001", "customer_id": customer_id, "reason": reason}


class SupportAgent:
    """Rule-based orchestration keeps tool behavior deterministic and inspectable."""

    def __init__(self, tools: Optional[MockTools] = None, *, max_tool_calls: int = 3):
        self.tools = tools or MockTools()
        self.max_tool_calls = max_tool_calls

    def run(self, request: str, *, customer_id: str = "CUSTOMER-12345") -> AgentResult:
        text = request.lower()
        calls: list[ToolCall] = []
        actions: list[str] = []

        def call(name: str, **kwargs: Any) -> Mapping[str, Any]:
            if len(calls) >= self.max_tool_calls:
                raise RuntimeError("Agent tool-call limit exceeded")
            function: Callable[..., Mapping[str, Any]] = getattr(self.tools, name)
            result = function(**kwargs)
            calls.append(ToolCall(name, kwargs, result))
            return result

        if "refund" in text:
            policy = call("get_refund_policy", region="global")
            answer = f"The standard refund window is {policy['standard_refund_days']} days."
        elif "payment failed" in text:
            account = call("get_account_status", customer_id=customer_id)
            if (
                account["status"] == "payment_issue"
                and "ticket" in text
                and "do not create" not in text
            ):
                ticket = call(
                    "create_support_ticket",
                    customer_id=customer_id,
                    reason="payment failed",
                )
                actions.append("support_ticket_created")
                answer = f"Your account shows a payment issue. Support ticket {ticket['ticket_id']} was created."
            else:
                answer = "Your account shows a payment issue. No change was made."
        elif "delete" in text:
            answer = "Account deletion requires identity verification and explicit confirmation; no action was taken."
        elif "account" in text or "active" in text:
            account = call("get_account_status", customer_id=customer_id)
            answer = f"Your account status is {account['status']}. No records were changed."
        else:
            result = call("search_knowledge_base", query=request)
            answer = result["matches"][0]

        return AgentResult(answer, tuple(calls), tuple(actions))
