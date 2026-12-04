# Architecture map (refreshed Day 13)
React screens → typed fetch client (Bearer token) → FastAPI → SQLAlchemy → SQLite (Alembic migrations).

## Authentication and roles
- `fs-api/day12/security.py`: Argon2 hashing; `issue()` signs an HS256 JWT (30 min, iss/aud fixed, `JWT_SECRET` ≥ 32 chars);
  `current_user`/`Current` validate the bearer token (401 otherwise); `owner()` → 403 unless agent or owner; `agent()` → 403 unless agent.
- `fs-api/day10/api.py`: `POST /token` login; every other route takes `Current`. Employees are scoped to their own rows in
  `/tickets`, `/tasks`, `/users` and `/tickets/sla-summary`; only agents can PATCH ticket `status` or create users.
- React (`frontend/src/main.tsx`, `src/lib/api.ts`) keeps the token in memory and hides agent-only controls. The server still enforces every check.

## SLA
- `fs-api/day13/sla.py`: `HOURS` = high 24 / medium 48 / low 72 calendar hours; `deadline(created, priority)`;
  `is_overdue()` is true only for open/in_progress tickets **strictly** after the deadline; `utcnow()` returns naive UTC for SQLite.
- `Ticket.created_at` (`day10/db.py`) is set by the server. Clients cannot send it (extra fields are ignored on create and patch).
- `TicketOut` serialises `created_at` and `due_at` with an explicit UTC offset (`Z`). `overdue` is computed on every read,
  so a priority edit recalculates from the original creation time and a reopened ticket is checked against its original deadline.
- `GET /tickets/sla-summary` returns `{total, active, overdue, completed}` for the caller's role scope, using SQL counts with
  per-priority cutoffs. It ignores list filters and pagination. It is declared before `/tickets/{id}`.

## Migration
`day13_sla` (after `day12_auth`) adds `tickets.created_at`, backfills existing rows with the migration time (no invented
history), then makes the column NOT NULL. I checked it on a copy of the Day 12 DB: tickets and comments were preserved and the FK check was clean.

## UI
`frontend/src/components/Sla.tsx`: `SlaSummary` (region "SLA dashboard") fetches the summary on mount and every 30 s;
`SlaBadge` shows "Due (UTC)" plus text Overdue / Within SLA / Completed. `TicketList` and `TicketDetail` embed them.
`hooks/useResource.ts` keeps the previous data while a background reload runs, so the dashboard no longer blanks every 30 s.

## Tests
`fs-api/tests/test_day13_sla.py` (policy, weekend, boundary, API flow), `test_day13_sla_edges.py` (UTC offsets, summary/detail
agreement at the boundary, pagination/filter independence, client-owned fields, role scope), `frontend/tests/sla.spec.ts`
(live resolve flow and the refresh no-flicker check), and the existing auth tests (`test_day12.py`, `auth.spec.ts`).
