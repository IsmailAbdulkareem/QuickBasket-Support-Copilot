# Tasks: Separate Customer Chat & Staff Panel + API Resilience

- Plan: specs/07-separate-ui/plan.md

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (U1–U5): Write failing tests for `GET /pending`, API error resilience, and separate Customer/Staff UI | Files: tests/test_api.py, tests/test_frontend.py | Done when: `uv run pytest tests/test_api.py tests/test_frontend.py` runs and fails
- [x] 2 (U3, U4): Implement `GET /pending` and graceful `try/except` error handling in `copilot/api.py` | Files: copilot/api.py | Done when: `uv run pytest tests/test_api.py` passes
- [x] 3 (U1, U2, U5): Separate `frontend/index.html` (Customer Chat) and `frontend/staff.html` (Staff Panel) with in-flight button disabling | Files: frontend/index.html, frontend/staff.html | Done when: `uv run pytest tests/test_frontend.py` passes
- [x] Last (U1–U5): Run `uv run pytest`, set `specs/07-separate-ui/spec.md` status to `Done`, commit and push `bonus/separate-ui` | Files: specs/07-separate-ui/spec.md | Done when: all tests are green
- [x] 4 (U6): Write failing test `test_U6a` for preserving typed reason during polling | Files: tests/test_frontend.py | Done when: `uv run pytest tests/test_frontend.py -k U6a` runs and fails
- [x] 5 (U6): Preserve pending input focus and draft reason across 5s polling in `frontend/staff.html` | Files: frontend/staff.html | Done when: `uv run pytest` passes
- [x] 6 (U7–U9): Write failing tests `test_U7a`, `test_U8a`, `test_U9a` | Files: tests/test_api.py, tests/test_frontend.py, tests/test_agent.py | Done when: `uv run pytest -k "U7a or U8a or U9a"` runs and fails
- [x] 7 (U7): Add `GET /chat/status` (and resolved reply tracking) in `copilot/api.py` | Files: copilot/api.py | Done when: `uv run pytest tests/test_api.py` passes
- [x] 8 (U7, U8): Poll `/chat/status` on waiting and persist chat/thread in `localStorage` in `frontend/index.html` | Files: frontend/index.html | Done when: `uv run pytest tests/test_frontend.py` passes
- [x] 9 (U9): Tighten language-matching rule in `copilot/agent.py` system prompt | Files: copilot/agent.py | Done when: `uv run pytest` passes and changes are pushed
- [x] 10 (U9): Default system prompt language to English unless customer writes Urdu/Roman Urdu, and poll `/chat/status` immediately on wait | Files: copilot/agent.py, copilot/api.py, frontend/index.html | Done when: `uv run pytest` passes
- [ ] 11 (U10): Add rule in `copilot/agent.py` requiring `issue_refund` call after `check_refund` returns eligible | Files: copilot/agent.py, tests/test_agent.py | Done when: `uv run pytest` passes
