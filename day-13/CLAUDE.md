# Day 13 repository context (AGENTS.md; CLAUDE.md is an identical copy)
Employee-support tickets with SLA tracking. `fs-api/` = FastAPI + SQLAlchemy 2 + Alembic on SQLite (Python 3.12);
`frontend/` = React 19 + Vite + TypeScript with Playwright E2E. Generated with Claude Code `/init`, then trimmed and merged
with the original rules. Spec: `specs/001-sla/` (spec, plan, tasks); constitution: `.specify/memory/constitution.md`.

## Where things live
- API app: `fs-api/day10/api.py` (`day10.api:app`): all routes, Pydantic schemas, problem+json errors, role-scoped queries.
- Models/engine: `fs-api/day10/db.py` (`Ticket.created_at` default `utcnow`; engine from `DATABASE_URL`).
- Auth: `fs-api/day12/security.py`: Argon2 hashing, HS256 JWT (30 min, fixed iss/aud), `Current` dependency validates the
  token; `owner(user, owner_id)` returns 403 unless agent or owner; `agent(user)` gates status changes and user creation.
  List endpoints scope employees to their own rows (`/tickets`, `/tasks`, `/tickets/sla-summary`).
- SLA policy: `fs-api/day13/sla.py`: `HOURS` high 24 / medium 48 / low 72 calendar hours, `ACTIVE` = open/in_progress,
  `deadline()`, `is_overdue()` (strictly after due), `utcnow()` naive UTC, `as_utc()` for output.
- SLA API: `TicketOut` in `day10/api.py` serialises `created_at`/`due_at` with explicit UTC and computes `overdue`;
  `GET /tickets/sla-summary` repeats the rule in SQL (declared before `/tickets/{id}`). Keep both in sync with `HOURS`.
- Migrations: `fs-api/migrations/versions/` chain `b3c47ac2faba` → `2138310bb26b` → `day12_auth` → `day13_sla`
  (`day13_sla` backfills legacy tickets with migration time; never invent historical dates).
- React: entry `frontend/src/main.tsx` (login, view switching, no router); fetch client + types `src/lib/api.ts`
  (bearer token in memory); `src/hooks/useResource.ts` (abortable fetch + `reload`); `src/components/Sla.tsx`
  (`SlaSummary` polls `/tickets/sla-summary` every 30 s and on remount; `SlaBadge` shows due time + text state),
  embedded by `TicketList.tsx` and `TicketDetail.tsx`.
- Tests: `fs-api/tests/test_day12.py` (`scenario` fixture, temp DB, own JWT secret), `test_day13_sla.py`,
  `test_day13_sla_edges.py`; browser `frontend/tests/auth.spec.ts`, `sla.spec.ts`.

## Commands (see README.md)
- Everything touching the DB, auth, seeding or E2E runs through `python ../scripts/local_env.py ...`; it injects
  secrets from git-ignored `.local-training.json` and `DATABASE_URL=fs-api/day13_local.db`. Without it the app falls back
  to `day12.db`. On Windows pass the venv python path and `npm.cmd`.
- Backend (from fs-api): `alembic upgrade head`, `python ../scripts/seed_sla.py`, `python -m pytest -q`,
  `uvicorn day10.api:app --host 127.0.0.1 --port 8013`.
- Frontend (from frontend): `.env.local` `VITE_API_BASE_URL=http://127.0.0.1:8013`; `npm run dev` (5173, strict; CORS
  allows 5173 only); `npm run build`; `python ../scripts/local_env.py npm.cmd test`.
- SLA E2E resolves a ticket: rerun only on a freshly reset Day 13 DB. Never reset or modify the Day 12 database.

## Rules
- Preserve role checks, UTC deadlines, calendar-hour rules, existing API contracts and migration history.
- Server owns SLA calculation; the browser never computes deadlines; clients cannot set `created_at`/`due_at`.
- Do not log or capture tokens, credentials or password hashes. No real employee data in fixtures.
- Review small diffs; map each task to FR IDs (specs/001-sla/tasks.md); record actual evidence and limitations.
