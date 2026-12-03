# Implementation Plan: SLA tracking

**Branch**: `001-sla` | **Date**: 2026-12-03 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-sla/spec.md`, plus the developer-confirmed
policy: deadline = `created_at` + 24/48/72 calendar hours for high/medium/low, UTC, weekends
counted, no holidays.

## Summary

Each ticket gets a server-owned SLA. A new `tickets.created_at` column (UTC, set only by the
server; legacy rows are backfilled with the migration time) is the single stored input. The
deadline and overdue flag are computed on read by pure functions in `fs-api/day13/sla.py`, using
an injectable clock. A new role-scoped `GET /tickets/summary` returns
total/active/overdue/resolved-closed counts through one SQL query, independent of list filters and
pagination. The React list and detail views show the server deadline as explicit UTC text with an
`Overdue`/`On time` label. A summary panel refreshes on navigation and every 30 s. No new services
or dependencies.

## Technical Context

**Language/Version**: Python 3.12+ (backend), TypeScript ~5.7 / React 19 (frontend), Node 22

**Primary Dependencies**: FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, PyJWT and argon2-cffi
(existing Day 12 auth); Vite 6, Playwright. **No new dependencies.**

**Storage**: SQLite through SQLAlchemy and Alembic. New revision `day13_sla` adds
`tickets.created_at`.

**Testing**: pytest with FastAPI `TestClient` (a `get_now` dependency override gives a
deterministic clock); Alembic upgrade test on a temporary SQLite file; Playwright live workflow
against a local uvicorn server on port 8012 and Vite on port 5174.

**Target Platform**: Local training app (Windows/Linux dev machine), browser (Chromium).

**Project Type**: Web application (FastAPI backend `fs-api/` + React SPA `frontend/`).

**Performance Goals**: Summary is one aggregate SQL query per request. A 30 s poll per open list
view is negligible at training scale.

**Constraints**: UTC only; server-owned SLA; Day 12 auth and role isolation unchanged; schema
changes only through a new migration; no secrets in output; no external services.

**Scale/Scope**: A few users and tens to hundreds of tickets. 1 new backend module, 1 migration,
1 new endpoint, 3 new read-only response fields, 1 new React component, and small edits to 4
frontend files.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Pre-design | Post-design |
|---|---|---|---|
| I. Specification First | Work traces to `spec.md` US1–US4 / FR1–FR5 / NFR; nothing unspecified added | PASS | PASS: every artifact maps to an FR (see contracts). The out-of-scope items (business hours, holidays, escalation, breach history) are excluded. |
| II. Preserve Stack & Authorization | FastAPI, React and SQLite kept; new migration only; Day 12 auth enforced on new endpoint | PASS | PASS: `day13_sla` is chained after `day12_auth` with no edits to older revisions. `/tickets/summary` uses `Current` and the same role filter as `/tickets`. No new services. |
| III. UTC, Deterministic Clocks, Server-Owned SLA | UTC storage and exchange; injected clock in tests; client displays only | PASS | PASS: `UTCDateTime` type, ISO 8601 `+00:00` output, a `get_now` dependency that tests override, and the client only formats strings (R2, R3, R9). |
| IV. No Secrets, Validated Input, Role Isolation | Server validation; client-owned SLA fields rejected; role-scoped counts | PASS | PASS: `extra='forbid'` returns 422 for `created_at`/`deadline`/`overdue` (R6). Summary scoping is tested for employee and agent. `seed_sla` reads no new secrets and prints none. |
| V. Tests Pass Before Review, Focused Diffs | Unit, API and browser tests planned; diff limited to the SLA feature | PASS | PASS: unit (`sla.py`), API (`get_now` override), migration and Playwright (`sla.spec.ts`) tests. The only shared-code change is an additive, opt-in `refreshMs` argument to `useResource`. |

No violations, so Complexity Tracking is empty.

**Known side effect, accepted under FR5/R6**: `TicketIn` and `TicketPatch` now reject *any*
unknown body key with 422, not only the SLA fields. Existing clients and tests send only known
fields, and the endpoint matrix test will confirm this.

## Project Structure

### Documentation (this feature)

```text
specs/001-sla/
├── plan.md              # This file
├── research.md          # Phase 0: decisions R1–R10
├── data-model.md        # Phase 1: Ticket fields, rules, summary, migration
├── quickstart.md        # Phase 1: validation guide
├── contracts/
│   ├── tickets-sla-api.md   # REST changes + GET /tickets/summary
│   └── ui.md                # Display/refresh contract and Playwright selectors
└── tasks.md             # Phase 2 (/speckit-tasks, not created here)
```

### Source Code (repository root)

```text
fs-api/
├── day10/
│   ├── api.py            # EDIT: TicketOut + created_at/deadline/overdue; extra='forbid' on TicketIn/TicketPatch;
│   │                     #       create_ticket sets created_at from get_now; GET /tickets/summary (before /tickets/{id})
│   └── db.py             # EDIT: UTCDateTime TypeDecorator; Ticket.created_at (NOT NULL, index, default=utc_now)
├── day13/
│   ├── __init__.py       # NEW
│   ├── sla.py            # NEW: SLA_HOURS, ACTIVE_STATUSES, utc_now, get_now, deadline_for, is_overdue,
│   │                     #      overdue_clause(now), summary(db, user, now), to_out(ticket, now)
│   └── seed_sla.py       # NEW: local-only idempotent overdue-ticket fixture for the live browser test
├── migrations/versions/
│   └── day13_sla.py      # NEW: add created_at, backfill with one migration time, NOT NULL, index
└── tests/
    ├── test_day13_sla.py        # NEW: pure-function + SQL-clause boundary tests (fixed datetimes)
    ├── test_day13_api.py        # NEW: API tests with get_now override; summary scoping; 422 on client SLA fields
    └── test_day13_migration.py  # NEW: Alembic upgrade/downgrade with raw-SQL legacy rows

frontend/
├── src/
│   ├── lib/api.ts                  # EDIT: Ticket SLA fields, TicketSummary type, utcLabel()
│   ├── hooks/useResource.ts        # EDIT: optional refreshMs (background reload, keeps data)
│   ├── components/SlaSummary.tsx   # NEW: summary region, 30 s refresh
│   ├── components/TicketList.tsx   # EDIT: render <SlaSummary/>; Deadline + Overdue/On time text per item
│   └── components/TicketDetail.tsx # EDIT: Deadline + Overdue/On time text
└── tests/
    └── sla.spec.ts                 # NEW: live Playwright SLA workflow (credentials from env, as auth.spec.ts)
```

**Structure Decision**: Keep the existing web-app layout (`fs-api/` + `frontend/`). New SLA logic
goes in `fs-api/day13/sla.py`, as the developer asked. `day10/api.py` only wires it in, and
`day10/db.py` only gains the column and its UTC type. This keeps the Day 12 security code
(`day12/security.py`) untouched.

## Implementation Notes (for /speckit-tasks)

1. **Order**: `db.py` type and column → migration → `sla.py` with unit tests → API wiring and API
   tests → migration test → frontend types, hook, components → `seed_sla.py` → `sla.spec.ts`.
2. **Route order**: `@app.get('/tickets/summary')` must be declared above `@app.get('/tickets/{id}')`.
3. **Response building**: `list_tickets`, `get_ticket`, `create_ticket` and `update_ticket` return
   `sla.to_out(ticket, now)`, so `TicketOut` never computes time itself.
4. **Existing fixture compatibility**: the Day 12 test fixture builds the schema with
   `Base.metadata.create_all` and inserts `Ticket(...)` without `created_at`. The ORM default
   `utc_now` fills it, so those tests need no changes.
5. **Pre-existing observation (not in scope)**: README step 4 mentions port 5173, but the code
   (CORS, `package.json`, Playwright) uses 5174. The plan follows the code. Fixing the README
   belongs in a separate change.

## Complexity Tracking

No constitution violations to justify.
