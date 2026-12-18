"""Terminal CLI for QuickBasket Support Copilot chat and log inspection."""

import argparse
import json
from pathlib import Path
import sys
from typing import Any, TextIO
import uuid

from langchain_core.messages import AIMessage

from copilot.agent import build_agent
from copilot.config import get_model
from copilot.logs import summarize_logs
from copilot.store import Store


def _extract_reply_from_state(agent: Any, config: dict[str, Any], fallback: str) -> str:
    """Read the final assistant message from agent state if available."""
    try:
        snapshot = agent.get_state(config)
        messages = snapshot.values.get("messages", [])
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and msg.content:
                return str(msg.content)
    except Exception:
        pass
    return fallback


def run_chat(
    agent: Any = None,
    stdin: TextIO | None = None,
    log_path: str | Path = "logs/copilot.jsonl",
) -> int:
    """Run the interactive terminal chat loop (R27)."""
    if agent is None:
        store = Store()
        model = get_model()
        agent = build_agent(model=model, store=store, log_path=log_path)

    input_stream = stdin if stdin is not None else sys.stdin
    thread_id = uuid.uuid4().hex[:8]
    print("QuickBasket Support Copilot. Type 'new' for a new chat or 'exit' to quit.")

    while True:
        if stdin is None:
            print("You: ", end="", flush=True)
        raw = input_stream.readline()
        if raw == "":
            break

        text = raw.strip()
        if not text:
            continue
        if text.lower() == "exit":
            print("Goodbye.")
            break
        if text.lower() == "new":
            thread_id = uuid.uuid4().hex[:8]
            print("Started a new chat.")
            continue

        config = {"configurable": {"thread_id": thread_id}}
        final_reply = ""
        for chunk in agent.stream(
            {"messages": [{"role": "user", "content": text}]},
            config=config,
            stream_mode="updates",
        ):
            if not isinstance(chunk, dict):
                continue
            for update in chunk.values():
                if not isinstance(update, dict):
                    continue
                for msg in update.get("messages", []):
                    if isinstance(msg, AIMessage):
                        for tc in getattr(msg, "tool_calls", []) or []:
                            print(f"...using {tc.get('name', 'tool')}", flush=True)
                        if msg.content:
                            final_reply = str(msg.content)

        final_reply = _extract_reply_from_state(agent, config, final_reply)
        print(f"Copilot: {final_reply}")

    return 0


def _format_log_line(record: dict[str, Any]) -> str:
    """Format a single JSON log record into a readable terminal line."""
    ts = record.get("time", "")
    level = record.get("level", "INFO")
    event = record.get("event", "")
    thread_id = record.get("thread_id")
    prefix = f"[{ts}] {level} {event}"
    if thread_id:
        prefix += f" (thread={thread_id})"

    extras = {
        k: v
        for k, v in record.items()
        if k not in {"time", "level", "event", "thread_id"}
    }
    if extras:
        return f"{prefix} {json.dumps(extras, ensure_ascii=False)}"
    return prefix


def run_logs(
    log_path: str | Path = "logs/copilot.jsonl",
    last: int | None = None,
) -> int:
    """Print log summary or the last N log lines in readable form (L8)."""
    target = Path(log_path)
    if last is None:
        summary = summarize_logs(target)
        for key, value in summary.items():
            print(f"{key}: {value}")
        return 0

    if not target.exists():
        print("No log entries yet.")
        return 0

    lines = [line.strip() for line in target.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        print("No log entries yet.")
        return 0

    selected = lines[-last:] if last > 0 else []
    for raw in selected:
        record = json.loads(raw)
        print(_format_log_line(record))
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for QuickBasket Support Copilot."""
    parser = argparse.ArgumentParser(prog="copilot.cli")
    subparsers = parser.add_subparsers(dest="command", required=True)

    chat_parser = subparsers.add_parser("chat", help="Start interactive support chat")
    chat_parser.add_argument("--log-path", default="logs/copilot.jsonl")

    logs_parser = subparsers.add_parser("logs", help="View log summary or recent lines")
    logs_parser.add_argument("--last", type=int, default=None)
    logs_parser.add_argument("--log-path", default="logs/copilot.jsonl")

    args = parser.parse_args(argv)
    if args.command == "chat":
        return run_chat(log_path=args.log_path)
    if args.command == "logs":
        return run_logs(log_path=args.log_path, last=args.last)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
