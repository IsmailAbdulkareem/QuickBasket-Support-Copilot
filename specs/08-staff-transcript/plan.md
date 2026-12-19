# Plan: Staff Transcript & Activity Log Viewer

- Spec: specs/08-staff-transcript/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Add a `read_recent_logs(path, limit=50)` helper in `copilot/logs.py` (or directly in `copilot/logs.py` so both CLI and API can share it) and expose `GET /logs/recent` in `copilot/api.py` (`limit: int = Query(50, ge=1, le=200)`). Update `frontend/staff.html` to fetch `/logs/recent`, populate a `thread-filter` dropdown of seen `thread_id`s (preserving the selected value across refreshes), and render a readable **Conversation & Activity Transcript** card (`transcript-list`) showing customer messages, AI tool calls, approvals, blocks, errors, and AI replies.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| copilot/logs.py | changed | Add `read_recent_logs(path, limit=50)` returning the last `limit` parsed JSON log records |
| copilot/api.py | changed | Add `GET /logs/recent` endpoint (T1, T2) |
| frontend/staff.html | changed | Add Conversation & Activity Transcript section with `thread-filter` and `/logs/recent` rendering (T3) |
| tests/test_api.py | changed | Add `test_T1a`, `test_T1b`, and `test_T2a` for `GET /logs/recent` |
| tests/test_frontend.py | changed | Add `test_T3a` for `transcript-list`, `thread-filter`, and `/logs/recent` in `staff.html` |

## 3. Data
```json
[
  {"time": "2026-12-21T14:05:09", "level": "INFO", "event": "message_in", "thread_id": "web-1", "text": "Where is qb1005?", "chars": 16},
  {"time": "2026-12-21T14:05:10", "level": "INFO", "event": "tool_call", "thread_id": "web-1", "tool": "get_order", "args": {"order_id": "qb1005"}, "ok": true, "ms": 4},
  {"time": "2026-12-21T14:05:11", "level": "INFO", "event": "message_out", "thread_id": "web-1", "text": "Order QB-1005 is out for delivery."}
]
```

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `read_recent_logs(path, limit=50)` | `path`, `limit` | list of last `limit` dicts (chronological; `[]` if missing) | T1 |
| `get_logs_recent(limit=50)` | `limit: int = Query(50, ge=1, le=200)` | JSON list of recent masked log records | T1, T2 |
| `renderTranscript(records)` | list of log dicts | renders filtered transcript rows in `staff.html` | T3 |

## 5. Screens
- **Staff Panel (`frontend/staff.html`):** Full-width **Conversation & Activity Transcript** card with a `thread-filter` `<select>` (`All threads` or specific `thread_id`) and color-coded event badges (`Customer`, `AI`, `Tool`, `Approval`, `Blocked`, `Error`).

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_T1a_get_logs_recent_returns_chronological_records` | T1-a | tests/test_api.py |
| `test_T1b_get_logs_recent_respects_limit_and_missing_file` | T1-b | tests/test_api.py |
| `test_T2a_get_logs_recent_preserves_pii_masking` | T2-a | tests/test_api.py |
| `test_T3a_staff_page_has_transcript_viewer_and_thread_filter` | T3-a | tests/test_frontend.py |

## 7. Risks
- **XSS in transcript rendering:** Always use `textContent` (not `innerHTML` with raw message text) when rendering customer messages or AI replies in `staff.html`.
