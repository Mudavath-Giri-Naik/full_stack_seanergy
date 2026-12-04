# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Day 13 of a training project: an employee-support ticket system with SLA tracking. `fs-api/` is a FastAPI + SQLAlchemy + Alembic backend (Python 3.12). `frontend/` is a React 19 + Vite + TypeScript UI with Playwright E2E tests. `scripts/` holds helper scripts that run from the repo root or `fs-api/`.

The README says to leave earlier Day 12 work alone. Only reset or re-seed the Day 13 disposable DB (`fs-api/day13_local.db`), never a Day 12 database. The README also points to `CLAUDE_PROMPT.md` for the full workflow, evidence and DOCX steps. That file is not in the repo.

## Credentials and environment (important)

- `scripts/local_env.py COMMAND...` runs a command with secrets loaded from the git-ignored `.local-training.json` at the repo root. It creates that file on first use. The secrets are `JWT_SECRET`, `EMPLOYEE_PASSWORD`, `SECOND_EMPLOYEE_PASSWORD` and `AGENT_PASSWORD`. It also sets `DATABASE_URL=sqlite:///<repo>/fs-api/day13_local.db`. **Never print, log or capture these credentials.**
- Anything that touches the real DB, auth, seeding or E2E must go through `local_env.py`. Without it, `DATABASE_URL` falls back to `sqlite:///day12.db` (in `day10/db.py` and `migrations/env.py`), which is the wrong database, and `JWT_SECRET` is missing, so token handling raises `RuntimeError`.
- Use the same Python venv for everything. On Windows, use `npm.cmd` when you call npm through `local_env.py`.
- Seeded accounts: `anita@example.test` and `ravi@example.test` (employees) and `agent@example.test` (agent).

## Commands

Backend (run from `fs-api/`, venv active):
```
python -m pip install -r requirements.txt
python ../scripts/local_env.py python -m alembic upgrade head
python ../scripts/local_env.py python -m day12.seed          # accounts (use day12 seed, not the historical day10 seed)
python ../scripts/local_env.py python ../scripts/seed_sla.py # SLA fixture tickets (also runs day12 seed)
python -m pytest -q                                          # all tests
python -m pytest tests/test_day13_sla.py::test_sla_api -q    # single test
python ../scripts/local_env.py python -m uvicorn day10.api:app --host 127.0.0.1 --port 8013
```
Pytest needs no secrets because the `scenario` fixture in `tests/test_day12.py` sets its own `JWT_SECRET` and uses a temp SQLite DB. Other test modules import it with `from test_day12 import scenario`.

Frontend (run from `frontend/`):
```
# .env.local: VITE_API_BASE_URL=http://127.0.0.1:8013   (.env.example still shows 8012)
npm install && npx playwright install chromium
npm run dev                                   # Vite on localhost:5173 (strict port; CORS only allows 5173)
npm run build                                 # tsc --noEmit + vite build
python ../scripts/local_env.py npm test       # Playwright; needs dev server + backend running
npx playwright test tests/sla.spec.ts         # single spec (still via local_env.py for AGENT_PASSWORD)
```
Run the SLA E2E (`tests/sla.spec.ts`) against a freshly seeded, isolated DB. The test resolves a ticket, which changes its status.

## Architecture

The module names reflect history: each "day" folder layers on top of the previous one, and the old names are kept on purpose.
- `day10/db.py`: SQLAlchemy models (`Task`, `User`, `Ticket`, `Comment`), `make_engine`, `get_db`, and the engine built from `DATABASE_URL`. SQLite foreign keys are turned on by a connect listener.
- `day10/api.py`: **the** current app (`day10.api:app`). It holds every route and Pydantic schema. Errors are returned as RFC 7807 `application/problem+json` via exception handlers (`problem()`). Helpers: `find`/`save`/`patch`; an `IntegrityError` becomes a 409.
- `day12/security.py`: Argon2 password hashing, HS256 JWT (30 min, fixed `iss`/`aud`), the `Current` user dependency, and the authorization helpers `owner(user, owner_id)` and `agent(user)`. Rules: employees only see their own tasks and tickets; agents see everything; only agents can change ticket `status` or create users.
- `day13/sla.py`: SLA rules (`HOURS`: high 24h, medium 48h, low 72h; `ACTIVE` = open/in_progress). The DB stores naive UTC. `utcnow()` returns a naive UTC value and `as_utc()` attaches the timezone on output. `TicketOut` computes `due_at`, `overdue` and `tracking_started_at`. `/tickets/sla-summary` repeats the overdue logic in SQL. If you change the rules, keep `HOURS`, `is_overdue` and that query in sync. The route has to be declared before `/tickets/{id}`.
- Migrations in `fs-api/migrations/versions/` form a linear chain: `b3c47ac2faba` → `2138310bb26b` → `day12_auth` → `day13_sla`.
- The top-level `fs-api/*.py` files (`tickets.py`, `task.py`, `main.py`, `diagnostic.py`, `rest_demo.py`) and `day10/memory.py`/`demo*.py` are earlier-day exercises. They have their own tests (`test_tickets.py`, `test_diagnostic.py`) and are separate from the API.
- Frontend: `src/lib/api.ts` is the single fetch wrapper. It keeps the bearer token in a module variable (`setToken`), reads the base URL from `VITE_API_BASE_URL`, and mirrors the backend types. `src/main.tsx` handles login and switches between views (list, create, detail, practice) with local state; there is no router. Components live in `src/components/`, and data loading uses `hooks/useResource.ts`. Playwright tests find elements by accessible role and label, so keep labels and ARIA names stable.
