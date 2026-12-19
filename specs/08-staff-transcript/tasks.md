# Tasks: Staff Transcript & Activity Log Viewer

- Plan: specs/08-staff-transcript/plan.md

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (T1–T3): Write failing tests for `GET /logs/recent` and Staff Panel transcript UI (`test_T1a`–`test_T3a`) | Files: tests/test_api.py, tests/test_frontend.py | Done when: `uv run pytest tests/test_api.py tests/test_frontend.py` runs and fails
- [x] 2 (T1, T2): Implement `read_recent_logs` in `copilot/logs.py` and `GET /logs/recent` in `copilot/api.py` | Files: copilot/logs.py, copilot/api.py | Done when: `uv run pytest tests/test_api.py` passes
- [ ] 3 (T3): Add **Conversation & Activity Transcript** card and `thread-filter` to `frontend/staff.html` | Files: frontend/staff.html | Done when: `uv run pytest tests/test_frontend.py` passes
- [ ] Last (T1–T3): Run `uv run pytest`, set `specs/08-staff-transcript/spec.md` status to `Done`, commit and push | Files: specs/08-staff-transcript/spec.md | Done when: all tests are green
