# Add role-scoped SLA tracking to employee support tickets

**Branch:** `feature/day13-sla` → `main`

## Summary
- Server-owned SLA: deadline = `created_at` + 24/48/72 calendar hours (high/medium/low), UTC, weekends counted. A ticket is overdue only while open or in progress and strictly after its deadline (FR1, FR2).
- `GET /tickets/sla-summary` returns total/active/overdue/completed counts for the caller's role scope, independent of filters and pagination; anonymous callers get 401 (FR3).
- The list and detail views show "Due (UTC)" and a text state (Overdue / Within SLA / Completed). The summary refreshes on navigation and every 30 s (FR4).
- Alembic `day13_sla` backfills legacy tickets with the migration time; clients can't set `created_at` (FR5).

## Spec, plan, tasks
- Spec: `specs/001-sla/spec.md`; plan: `specs/001-sla/plan.md`; tasks with FR mapping and status: `specs/001-sla/tasks.md`.
- Spec Kit 1.4.8.dev0 (`specify init --integration claude`) ran in an isolated copy of the Day 12 baseline: real `/speckit-constitution`,
  `/speckit-plan`, `/speckit-tasks` and `/speckit-implement` (first task only) sessions. The output is in `evidence/speckit/`.

## Defects found and fixed in the starting implementation
1. `created_at` was serialised without a timezone (`2026-12-03T10:45:05`) while `due_at` had `+00:00`, so browsers would parse it as local time.
   It now serialises as explicit UTC (`Z`). Regression test: `test_timestamps_are_explicit_utc` (failed before, passes after).
2. Every 30 s SLA refresh blanked the dashboard and list because `useResource.reload()` cleared the data. A background reload now keeps the
   previous data. Regression test: Playwright `SLA dashboard 30-second refresh keeps counts visible` (failed before, passes after).
3. `frontend/.env.example` pointed at the Day 12 port 8012; it now points at 8013.

## Verification (actual runs, 2026-12-03, Windows 11, Python 3.12.16, Node 24.15)
- `python -m pytest -q` → 43 passed (`evidence/run/19_final_pytest_q.txt`)
- `pytest tests/test_day13_sla.py -v` → 8 passed; with the edge tests → 14 passed
- `npm run build` → success; `python ../scripts/local_env.py npm.cmd test` → 4 passed (`evidence/run/22_final_playwright.txt`)
- Migration on a copy of the Day 12 DB: 2 tickets and 2 comments preserved, `created_at` NOT NULL, FK check clean, Day 12 original hash unchanged.
- Authenticated API check (tokens redacted): anonymous 401; agent 5/4/1/1; employee 4/3/1/1 (`evidence/run/10_api_sla_check.txt`).

## AI usage
Claude Code (Sonnet 5.5) inspected the code, wrote the edge-case tests that exposed both defects, applied the fixes, and ran the tests and
captures. Spec Kit skills ran as headless Claude Code sessions. I reviewed every diff, rejected generated changes that would break the
existing contract (`/tickets/summary`, `extra='forbid'`), and verified the results with the runs listed above.

## Not done yet
Peer review, the reviewer/LMS score, the Cursor rule-use session and personal video notes are pending (see docs/review.md).
