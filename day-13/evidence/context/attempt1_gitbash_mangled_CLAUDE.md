# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Day 13 of a progressive training project: an employee-support ticket system with SLA tracking. `fs-api/` is a FastAPI + SQLAlchemy + Alembic backend (Python 3.12, SQLite); `frontend/` is a React 19 + Vite + TypeScript SPA with Playwright E2E tests. Each "day" added a layer in its own package. Leave earlier days' work intact, and never reset or reseed the Day 12 database.

The README mentions `CLAUDE_PROMPT.md`, which has the full workflow, evidence capture and DOCX insertion steps. That file is not committed. If it is present locally, read it before starting a task.

## Commands

Use one Python executable/venv for everything. Any command that needs secrets or the database **must** run through `scripts/local_env.py`. The wrapper injects `JWT_SECRET`, the seeded account passwords and `DATABASE_URL=sqlite:///fs-api/day13_local.db`. On first run it generates `.local-training.json` at the repo root. That file is private: never print, log or screenshot its contents.

Backend (from `fs-api/`):
```
python -m pip install -r requirements.txt
python ../scripts/local_env.py python -m alembic upgrade head
python ../scripts/local_env.py python -m day12.seed          # accounts (use day12 seed, NOT day10 seed)
python ../scripts/local_env.py python ../scripts/seed_sla.py  # SLA fixture tickets (also runs day12 seed)
python -m pytest -q                                          # tests set their own JWT_SECRET + temp DB
python -m pytest tests/test_day13_sla.py::test_sla_api -q     # single test
python ../scripts/local_env.py python -m uvicorn day10.api:app --host 127.0.0.1 --port 8013
python ../scripts/local_env.py python ../scripts/api_check.py # authenticated smoke check against :8013
```

Frontend (from `frontend/`; on Windows use `npm.cmd` under local_env.py):
```
# .env.local: VITE_API_BASE_URL=http://127.0.0.1:8013  (.env.example still points at Day 12's 8012)
npm install && npx playwright install chromium
npm run dev                                    # Vite on localhost:5173 (strict port; backend CORS allows only 5173)
npm run build                                  # tsc --noEmit + vite build (this is the type check)
python ../scripts/local_env.py npm test        # Playwright; needs dev server + backend running
python ../scripts/local_env.py npx playwright test tests/sla.spec.ts
```
The E2E tests need the password env vars and they change ticket status. Run them against a freshly seeded Day 13 DB only. Delete `fs-api/day13_local.db`, then migrate and seed again.

## Architecture

**The live API is `day10.api:app`.** It kept its Day 10 module name for compatibility, but it pulls in the later layers:
- `day10/db.py`: SQLAlchemy models (`User`, `Task`, `Ticket`, `Comment`) and the engine. The engine comes from `DATABASE_URL` (default `sqlite:///day12.db`). SQLite foreign keys are turned on per connection. `migrations/env.py` reads the same env var and ignores the `sqlalchemy.url` in `alembic.ini`.
- `day12/security.py`: Argon2 password hashing and HS256 JWTs (30-minute expiry, fixed `iss`/`aud`, and `JWT_SECRET` of at least 32 characters, read at call time). It also provides the `Current` user dependency and the `owner()`/`agent()` authorization guards. There are two roles. An `employee` sees only their own tasks and tickets. An `agent` sees everything and is the only role that can change ticket `status` or create users.
- `day13/sla.py`: the SLA rules, shared by the API, models and seed script. Deadlines are `created_at + {high:24, medium:48, low:72}h`. A ticket is overdue only while its status is in `ACTIVE` (`open`, `in_progress`). SQLite stores naive UTC, so `utcnow()` returns a naive datetime and `as_utc()` adds the offset back when serializing.

SLA data has two sources that must stay in sync. `TicketOut` computes `due_at`, `overdue` and `tracking_started_at` per ticket in Python. `GET /tickets/sla-summary` computes the same rule as a SQL expression built from `HOURS`. That route is declared before `/tickets/{id}` so the path matches correctly. Clients cannot set `created_at`; it is server-assigned.

All errors are returned as `application/problem+json` with `{type,title,status,detail,code}`. The frontend's `api()` surfaces `detail` as the error message.

Schema changes go in `fs-api/migrations/versions/`. The migrations so far are the initial tables, then task due date, then `day12_auth` (users.password_hash and role), then `day13_sla`.

**Tests:** `fs-api/tests/test_day12.py` defines the `scenario` fixture: a temp SQLite DB with users 1–2 as employees and user 3 as an agent, a `get_db` dependency override, and a dict of bearer headers keyed by user id. The Day 13 tests import it with `from test_day12 import scenario`. Root-level `test_tickets.py` and `test_diagnostic.py` cover older standalone modules from earlier days (`tickets.py`, `diagnostic.py`, `task.py`, `main.py`), which the API does not use.

**Frontend:** there is no router. `main.tsx` holds the auth state and switches views (`list`/`create`/`detail`/`practice`) with `useState`. The JWT lives only in memory, in the module-level `token` in `src/lib/api.ts`, so a page reload logs the user out. Components fetch data through `useResource(path)`, which provides abort-on-change and a `reload()`. The TypeScript types in `lib/api.ts` mirror the Pydantic models by hand, so update both when the API shape changes. The Playwright tests find elements by accessible role and label (for example the `SLA dashboard` region, `Change status` and `Save status`), so keep those labels stable.

**Scripts:** `seed_sla.py` adds three Anita-owned tickets that have already aged: an overdue high-priority ticket, a medium one in progress, and a resolved low one. `insert_screenshots.py` (needs `python-docx` and `pillow`) fills the `[[SCREENSHOT_N]]` cells in `Day_13_Hands_On.docx` with images from `screenshots/NN.png`.
