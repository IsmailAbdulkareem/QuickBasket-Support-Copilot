"""LangChain 1.x support agent and store tool wrappers for QuickBasket."""

import json
from pathlib import Path
from typing import Any

from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.tools import tool
from langgraph.checkpoint.base import BaseCheckpointSaver

from copilot.config import store_today
from copilot.store import Store

TOOL_NAMES: list[str] = [
    "get_order",
    "find_products",
    "check_refund",
    "issue_refund",
    "create_ticket",
]

_POLICIES_PATH = Path(__file__).resolve().parent.parent / "data" / "policies.md"


def _build_system_prompt(today: str) -> str:
    """Build the support copilot system prompt from data/policies.md and R25 rules."""
    policies = _POLICIES_PATH.read_text(encoding="utf-8").strip()
    return (
        f"You are the QuickBasket Support Copilot in Karachi. Today's date is {today}.\n\n"
        "Behavior rules:\n"
        "- Always use tools to look up real order, product, refund, and ticket facts; never invent or guess any order detail.\n"
        "- Always call check_refund before promising or issuing a refund.\n"
        "- Reply in the customer's language (English, Urdu, or Roman Urdu).\n"
        "- Talk only about QuickBasket orders, products, delivery, refunds, and store policies.\n"
        "- When you cannot solve a customer's problem, create a support ticket using create_ticket.\n\n"
        f"{policies}"
    )


def _make_tools(store: Store) -> list[Any]:
    """Create the five LangChain tools bound to a specific Store instance."""

    @tool
    def get_order(order_id: str) -> str:
        """Look up a QuickBasket order by ID.

        Use this whenever a customer asks about an order's status, items, dates,
        or delivery details.

        Args:
            order_id: The order ID in any format (for example 'QB-1001' or 'qb1001').
        """
        order = store.get_order(order_id)
        if order is None:
            return "not found"
        return json.dumps(order, ensure_ascii=False)

    @tool
    def find_products(query: str) -> str:
        """Search the QuickBasket product catalog by product name or SKU.

        Use this when a customer asks about product availability, stock, or price.
        Returns up to 5 matching products.

        Args:
            query: Part of the product name or SKU (case-insensitive).
        """
        return json.dumps(store.find_products(query), ensure_ascii=False)

    @tool
    def check_refund(order_id: str, sku: str, reason: str) -> str:
        """Check whether an item in an order is eligible for a refund and how much.

        Use this before promising or issuing any refund.

        Args:
            order_id: The order ID (for example 'QB-1001').
            sku: The product SKU in that order (for example 'F-102').
            reason: One of damaged, wrong_item, missing, expired, not_working, changed_mind.
        """
        return json.dumps(store.check_refund(order_id, sku, reason), ensure_ascii=False)

    @tool
    def issue_refund(order_id: str, sku: str, reason: str) -> str:
        """Issue a refund for one eligible item line in a delivered order.

        Use this only after checking eligibility with check_refund.

        Args:
            order_id: The order ID (for example 'QB-1001').
            sku: The product SKU in that order (for example 'F-102').
            reason: One of damaged, wrong_item, missing, expired, not_working, changed_mind.
        """
        return json.dumps(store.issue_refund(order_id, sku, reason), ensure_ascii=False)

    @tool
    def create_ticket(
        summary: str,
        category: str,
        priority: str,
        order_id: str | None = None,
    ) -> str:
        """Create a support ticket for QuickBasket staff follow-up.

        Use this when a problem cannot be resolved automatically or needs staff action.

        Args:
            summary: Short 1-to-200 character description of the issue.
            category: One of order_status, refund, delivery_problem, product_question, complaint, other.
            priority: One of low, normal, high, urgent.
            order_id: Optional related order ID (for example 'QB-1001'), or None.
        """
        return json.dumps(
            store.create_ticket(summary, category, priority, order_id=order_id),
            ensure_ascii=False,
        )

    return [get_order, find_products, check_refund, issue_refund, create_ticket]


def build_agent(
    model: BaseChatModel,
    store: Store,
    checkpointer: BaseCheckpointSaver[Any] | None = None,
    log_path: str | Path = "logs/copilot.jsonl",
) -> Any:
    """Build and return the LangChain 1.x support copilot agent."""
    _ = log_path  # Logging middleware is wired in Task 5.
    today = store._today.isoformat() if hasattr(store, "_today") else store_today()
    tools = _make_tools(store)
    system_prompt = _build_system_prompt(today)
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=system_prompt,
        checkpointer=checkpointer,
    )
