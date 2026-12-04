# Day 11 prompt and review log (actual actions)

Prompt: CLAUDE_PROMPT.md (Day 11). Reviewer/tool: Claude Code (Cursor was not available; no Cursor agent mode, Select Element or native browser was used).

## Environment decisions
- Default Python 3.11.9 < required 3.12, so the backend venv (fs-api/.venv) uses Python 3.12.16 (uv). `pip install -e .` failed (package discovery); dependencies were installed directly.
- Ports 8000 and 8001 were occupied by the user's existing Day 10 servers (day-10 venv). They were NOT stopped. Practice API: port 8010. frontend/.env.local: VITE_API_BASE_URL=http://localhost:8010 (CORS allows origin 5173 only, so the frontend port is unchanged).
- Databases: fs-api/day11_practice.db (setup + first test runs) and fs-api/day11_screens.db (screenshots). Day 10 databases untouched. No destructive resets.

## Results
- pytest -q: 30 passed. alembic upgrade head: 2 migrations. seed: 2 users, 4 tickets.
- GET /tasks, /users, /tickets: 200. OPTIONS /tickets with Origin 5173: 200, access-control-allow-origin http://localhost:5173.
- npm run build: pass. npm test: 4 passed (before changes and after changes).
- Lighthouse 12.8.2 accessibility: ticket list 100; user-flow snapshots all audits passed (25/25, 19/19, 23/23, 20/20). No findings -> no fixes needed.

## Code review changes (frontend/src, diff in git-diff-frontend-src.patch)
1. TaskFilterBar extracted: labelled group, live "Showing X of Y tasks" status, typed TaskFilter.
2. StatusPill shared by TaskCard and new TicketCard (duplicate pill markup removed; check mark for completed).
3. TaskCard wrapping layout (flex-wrap, min-width 0, overflow-wrap). Proposal A (compact, truncating) rejected because it hides title text (evidence/before-after/proposal-A-compact-narrow.png vs proposal-B-wrapping-narrow.png).
4. memo kept after measurement (memo-measurement.txt: 0 vs 80 renders over 10 keystrokes in dev/StrictMode). Not re-measured after refactor. React DevTools Profiler not used.
- Rules file frontend/.cursor/rules/components.mdc and AGENTS.md unchanged.

## Observations
- DevTools shows a (canceled) first request per resource: StrictMode double effect + AbortController in useResource (dev only).
- Error state produced by stopping the practice API; restored; Retry loaded "8 matching tickets" (04-recovered-after-retry.png).

## How screenshots were produced
- 01,06,07,08,04: Playwright Chromium screenshots (capture/*.mjs). 03: Playwright route delay / route fulfill, two captures stacked. 05: before/after Playwright captures at 360 px side by side.
- 02: real OS capture of a visible Chrome window with DevTools Network (capture/win-shot.ps1; cropped composite of the request list and POST headers pane).
- 09: Playwright screenshots of the real Lighthouse HTML reports (not the DevTools Lighthouse panel).
- 10: real OS capture of a PowerShell console window running npm run build and npm test.

## Still manual (not done by Claude)
- Watch the 3 videos; Cursor agent mode / parallel agents / native browser / Select Element; lab rubric review; LMS quiz and submission; remove the sample-submission note after review; commit/push.
