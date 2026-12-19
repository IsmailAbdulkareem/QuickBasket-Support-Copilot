"""FastAPI HTTP backend for QuickBasket Support Copilot (Bonus 3)."""

from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langgraph.types import Command
from pydantic import BaseModel, Field

from copilot.agent import build_agent
from copilot.config import get_model
from copilot.logs import log_event, read_recent_logs, summarize_logs
from copilot.store import Store


class ChatRequest(BaseModel):
    """Payload for POST /chat."""

    thread_id: str = Field(min_length=1)
    message: str


class ApproveRequest(BaseModel):
    """Payload for POST /approve."""

    thread_id: str = Field(min_length=1)
    decision: Literal["approve", "reject"]
    reason: str = ""


def _format_agent_result(
    result: dict[str, Any],
    thread_id: str,
    pending_by_thread: dict[str, list[dict[str, Any]]],
    latest_reply_by_thread: dict[str, str],
) -> dict[str, Any]:
    """Convert a LangGraph invoke result into an API response dict and update pending state."""
    interrupts = result.get("__interrupt__") or []
    if interrupts:
        pending: list[dict[str, Any]] = []
        for item in interrupts:
            value = getattr(item, "value", item) or {}
            for req in value.get("action_requests", []) if isinstance(value, dict) else []:
                pending.append(
                    {
                        "name": str(req.get("name", "issue_refund")),
                        "args": dict(req.get("args") or req.get("arguments") or {}),
                    }
                )
        pending_by_thread[thread_id] = pending
        latest_reply_by_thread.pop(thread_id, None)
        return {"status": "approval_required", "thread_id": thread_id, "pending": pending}

    pending_by_thread.pop(thread_id, None)
    reply = ""
    for msg in reversed(result.get("messages", [])):
        if isinstance(msg, AIMessage) and msg.content:
            reply = str(msg.content)
            break
    latest_reply_by_thread[thread_id] = reply
    return {"status": "ok", "thread_id": thread_id, "reply": reply}


def create_app(
    model: BaseChatModel | None = None,
    store: Store | None = None,
    log_path: str | Path = "logs/copilot.jsonl",
) -> FastAPI:
    """Create an isolated FastAPI application wired to a Store and agent."""
    active_store = store if store is not None else Store()
    active_model = model if model is not None else get_model()
    active_log = Path(log_path)
    agent = build_agent(model=active_model, store=active_store, log_path=active_log)
    pending_by_thread: dict[str, list[dict[str, Any]]] = {}
    latest_reply_by_thread: dict[str, str] = {}

    app = FastAPI(title="QuickBasket Support Copilot API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.post("/chat")
    def post_chat(req: ChatRequest) -> dict[str, Any]:
        """Send a customer message on a thread and return reply or approval request."""
        try:
            result = agent.invoke(
                {"messages": [{"role": "user", "content": req.message}]},
                config={"configurable": {"thread_id": req.thread_id}},
            )
            return _format_agent_result(
                result,
                req.thread_id,
                pending_by_thread,
                latest_reply_by_thread,
            )
        except Exception as exc:
            log_event(
                active_log,
                "error",
                level="ERROR",
                thread_id=req.thread_id,
                where="post_chat",
                error=str(exc),
            )
            return {
                "status": "ok",
                "thread_id": req.thread_id,
                "reply": "Sorry, I encountered a temporary error. Please try again in a moment.",
            }

    @app.post("/approve")
    def post_approve(req: ApproveRequest) -> dict[str, Any]:
        """Approve or reject a pending refund on a thread and resume the chat."""
        reason = req.reason.strip() or "No reason provided"
        log_event(
            active_log,
            "approval",
            thread_id=req.thread_id,
            tool="issue_refund",
            decision=req.decision,
            reason=reason,
        )
        decision_payload: dict[str, Any] = (
            {"type": "approve"}
            if req.decision == "approve"
            else {"type": "reject", "message": reason}
        )
        try:
            result = agent.invoke(
                Command(resume={"decisions": [decision_payload]}),
                config={"configurable": {"thread_id": req.thread_id}},
            )
            return _format_agent_result(
                result,
                req.thread_id,
                pending_by_thread,
                latest_reply_by_thread,
            )
        except Exception as exc:
            pending_by_thread.pop(req.thread_id, None)
            reply = "Sorry, the model hit a temporary error after your decision. Please try again."
            latest_reply_by_thread[req.thread_id] = reply
            log_event(
                active_log,
                "error",
                level="ERROR",
                thread_id=req.thread_id,
                where="post_approve",
                error=str(exc),
            )
            return {
                "status": "ok",
                "thread_id": req.thread_id,
                "reply": reply,
            }

    @app.get("/chat/status")
    def get_chat_status(thread_id: str = Query(..., min_length=1)) -> dict[str, Any]:
        """Return whether a thread is still awaiting approval or has a resolved reply."""
        if thread_id in pending_by_thread:
            return {
                "status": "approval_required",
                "thread_id": thread_id,
                "pending": pending_by_thread[thread_id],
            }
        reply = latest_reply_by_thread.get(thread_id, "")
        if not reply:
            for rec in reversed(read_recent_logs(active_log, limit=200)):
                if rec.get("thread_id") == thread_id and rec.get("event") == "message_out":
                    reply = str(rec.get("text", ""))
                    break
        return {
            "status": "ok",
            "thread_id": thread_id,
            "reply": reply,
        }

    @app.get("/pending")
    def get_pending() -> list[dict[str, Any]]:
        """Return all threads currently paused waiting for staff refund approval."""
        return [
            {"thread_id": tid, "pending": items}
            for tid, items in pending_by_thread.items()
        ]

    @app.get("/tickets")
    def get_tickets() -> list[dict[str, Any]]:
        """Return all tickets created in this API's store."""
        return active_store.list_tickets()

    @app.get("/refunds")
    def get_refunds() -> list[dict[str, Any]]:
        """Return all refunds issued in this API's store."""
        return active_store.list_refunds()

    @app.get("/logs/summary")
    def get_logs_summary() -> dict[str, int]:
        """Return the JSON Lines log summary."""
        return summarize_logs(active_log)

    @app.get("/logs/recent")
    def get_logs_recent(limit: int = Query(default=50, ge=1, le=200)) -> list[dict[str, Any]]:
        """Return up to the last `limit` masked log records in chronological order."""
        return read_recent_logs(active_log, limit=limit)

    return app
