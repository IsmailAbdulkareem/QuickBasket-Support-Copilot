# Spec: Staff Transcript & Activity Log Viewer

- Feature: 08 Staff Transcript Viewer
- Status: Checked

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
Support staff need to see the full conversation and action history (what the customer sent, which tools the AI called, any guardrail blocks or staff approvals, and what the AI replied) directly inside the Staff Panel without opening raw JSONL files in the terminal.

## 2. User stories
- As a support staff member, I want a live transcript view in the Staff Panel showing recent customer messages, AI tool calls, approvals, blocks, and replies, so that I can audit any chat in one place.
- As a support staff member, I want to filter the transcript by `thread_id` (or view all threads), so that I can follow one customer's conversation from start to finish.

## 3. Rules
- **T1:** `GET /logs/recent` accepts an optional `limit` query parameter (default `50`, bounded `1..200`) and returns the most recent log records from the API's log file in chronological order. If the log file does not exist or is empty, it returns an empty list `[]`.
- **T2:** All records returned by `GET /logs/recent` come directly from the masked JSON Lines log file, so personal data (phones, CNICs, emails, cards) is never exposed unmasked.
- **T3:** The Staff Panel displays a **Conversation & Activity Transcript** section backed by `GET /logs/recent`, with a `thread_id` filter dropdown and clear visual labels for customer messages, AI replies, tool calls, approvals, blocks, and errors.

## 4. Acceptance criteria
- **T1-a:** Given a log file with 3 events (`message_in`, `tool_call`, `message_out`), when `GET /logs/recent` is called, then HTTP 200 is returned with all 3 records in chronological order.
- **T1-b:** Given a log file with 5 events and `GET /logs/recent?limit=2`, when called, then only the last 2 events are returned; given a missing log file, `[]` is returned.
- **T2-a:** Given a customer message containing `0300-1234567` sent via `POST /chat`, when `GET /logs/recent` is called, then the returned record contains `[PHONE]` and never `0300-1234567`.
- **T3-a:** Given the Staff Panel HTML, when inspected, then it fetches `/logs/recent`, renders a transcript container (`transcript-list`), and includes a thread filter control (`thread-filter`).

## 5. Edge cases
- **Empty lines in JSONL:** Blank lines in the log file are skipped safely without failing JSON parsing.
- **Auto-refresh preserving selected thread filter:** When the Staff Panel refreshes every 5 seconds, the currently selected `thread_id` filter stays selected.

## 6. Not included
- Downloading or exporting logs as CSV.
- Editing or deleting historical log lines.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Should `GET /logs/recent` return records in chronological order (oldest-to-newest of the slice)? | Yes, chronological order reads naturally as a conversation transcript. |

## 8. Change log
- v1 (2026-12-19): first version
