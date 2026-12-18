"""Unit tests for Bonus 4: Frontend UI (F1 to F5)."""

from pathlib import Path

FRONTEND_HTML = Path("frontend/index.html")


def _load_html() -> str:
    """Read frontend/index.html content."""
    assert FRONTEND_HTML.exists(), "frontend/index.html does not exist yet"
    return FRONTEND_HTML.read_text(encoding="utf-8")


def test_F1a_frontend_has_chat_controls_and_calls_chat_endpoint() -> None:
    """F1-a: Frontend includes chat input, send button, transcript, and /chat fetch."""
    html = _load_html()
    assert "/chat" in html
    assert "chat-input" in html
    assert "chat-messages" in html
    assert "sendChat" in html


def test_F2a_frontend_has_new_chat_button_and_thread_reset() -> None:
    """F2-a: Frontend provides a New Chat control that resets thread_id."""
    html = _load_html()
    assert "New Chat" in html
    assert "newChat" in html
    assert "thread_id" in html


def test_F3a_frontend_handles_approval_required_and_posts_approve() -> None:
    """F3-a: Frontend handles approval_required and posts approve/reject decisions."""
    html = _load_html()
    assert "approval_required" in html
    assert "/approve" in html
    assert "approve" in html
    assert "reject" in html
    assert "approval-reason" in html


def test_F4a_frontend_fetches_tickets_refunds_and_logs_summary() -> None:
    """F4-a: Frontend fetches and renders /tickets, /refunds, and /logs/summary."""
    html = _load_html()
    assert "/tickets" in html
    assert "/refunds" in html
    assert "/logs/summary" in html


def test_F5a_frontend_contains_no_api_keys_or_llm_urls() -> None:
    """F5-a: Frontend never exposes API keys or calls external LLM endpoints."""
    html = _load_html()
    lower = html.lower()
    assert "groq_api_key" not in lower
    assert "aiza" not in lower
    assert "api.groq.com" not in lower
    assert "generativelanguage.googleapis.com" not in lower
