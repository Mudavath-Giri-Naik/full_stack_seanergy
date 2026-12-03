---

description: "Task list for SLA tracking (001-sla)"
---

# Tasks: SLA tracking

**Input**: Design documents from `/specs/001-sla/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/tickets-sla-api.md, contracts/ui.md, quickstart.md

**Tests**: Requested. The spec NFR asks for deterministic unit tests, API integration tests and one live Playwright workflow. Within each story, test tasks come first and must fail before implementation.

**Organization**: Tasks are grouped by user story (US1–US4 from spec.md). FR5 has no user story of its own. It is a blocking prerequisite (the `created_at` column, the migration and rejecting client-owned fields), so it lives in Phase 2.

## Format: `[ID] [P?] [Story?] [FR...] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: User story label (US1–US4). Story phases only.
- **[FR...]**: Functional requirement(s) from spec.md that the task satisfies (FR1–FR5). Every task has at least one, except pure validation tasks in the final phase, which are labelled with what they verify.
- Paths are relative to the repository root (`fs-api/` backend, `frontend/` SPA).

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the new module package and empty test files. No new dependencies (plan.md).

- [ ] T001 [FR1] [FR2] [FR3] Create the `day13` package with an empty `fs-api/day13/__init__.py`
- [ ] T002 [P] [FR1] [FR2] [FR3] [FR5] Create the shared API test fixture in `fs-api/tests/test_day13_api.py`: a `scenario(tmp_path)` fixture modelled on `scenario` in `fs-api/tests/test_day12.py` (temp SQLite, `Base.metadata.create_all`, `get_db` override, seeded employee/other-employee/agent with tokens), plus a settable fixed clock that overrides `day13.sla.get_now` through `app.dependency_overrides` (research.md R3). Clear the overrides on teardown.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The stored SLA input (`created_at`), the UTC type, the migration with backfill, the clock dependency and rejection of client-owned SLA fields. Every user story depends on these.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

### Tests for Foundational ⚠️

- [ ] T003 [P] [FR5] Write the migration test in `fs-api/tests/test_day13_migration.py`: on a temporary SQLite file run Alembic `upgrade day12_auth`, insert legacy users and tickets with **raw SQL** (no ORM), capture UTC `before`, run `upgrade head`, capture `after`. Assert every legacy row has the same non-null `created_at` with `before <= created_at <= after`, that index `ix_tickets_created_at` exists, and that `downgrade day12_auth` then `upgrade head` succeeds (quickstart.md §1, data-model.md "Migration day13_sla")
- [ ] T004 [P] [FR5] Add API tests to `fs-api/tests/test_day13_api.py` (uses T002 fixture): `POST /tickets` with `created_at`, with `deadline` and with `overdue` each return 422 `validation_error`; `PATCH /tickets/{own id}` with `deadline` returns 422; anonymous versions return 401 (auth before validation). Add the matrix rows from contracts/tickets-sla-api.md "Endpoint/role matrix additions" for POST/PATCH as a parametrized test in the same file
- [ ] T005 [P] [FR5] Add a unit test to `fs-api/tests/test_day13_sla.py` for `UTCDateTime`: writing a naive datetime raises, writing an aware UTC datetime round-trips through a temp SQLite session with `tzinfo == timezone.utc` (data-model.md V2)

### Implementation for Foundational

- [X] T006 [FR1] [FR5] Create `fs-api/day13/sla.py` with `SLA_HOURS = {'high':24,'medium':48,'low':72}`, `ACTIVE_STATUSES = {'open','in_progress'}`, `utc_now() -> datetime` (aware UTC) and FastAPI dependency `get_now() -> datetime` returning `utc_now()` (data-model.md "SLA policy"; research.md R3). Import nothing from `day10.api`, and import `day10.db.Ticket` only inside the functions that need it (T022, T023), because `day10/db.py` imports `utc_now` from this module (T007) and a top-level import would be circular
- [ ] T007 [FR5] In `fs-api/day10/db.py`, add a `UTCDateTime` SQLAlchemy `TypeDecorator` (stores naive UTC, rejects naive input on write, returns `tzinfo=timezone.utc` on read; research.md R2) and add `Ticket.created_at` per data-model.md `Ticket.created_at` (default `utc_now` imported from `day13.sla`). Depends on T006
- [ ] T008 [FR5] Create Alembic revision `fs-api/migrations/versions/day13_sla.py` (`revision='day13_sla'`, `down_revision='day12_auth'`) implementing data-model.md "Migration day13_sla" steps 1–4 with `batch_alter_table('tickets')` and a single `migration_time = datetime.now(timezone.utc)` captured once per upgrade (research.md R5). Do not edit existing revisions. Depends on T007
- [ ] T009 [FR5] In `fs-api/day10/api.py`, set `model_config = ConfigDict(extra='forbid')` on `TicketIn` and `TicketPatch`, and give `TicketOut` its own `model_config = ConfigDict(from_attributes=True)` so output is unaffected (data-model.md V1 for `Ticket.created_at`, `Ticket.deadline`, `Ticket.overdue`; research.md R6). Because `TicketOut` currently subclasses `TicketIn`, either redeclare it as its own `BaseModel` with the same fields or override `model_config` so `extra='forbid'` does not apply to output
- [ ] T010 [FR5] Run `python -m pytest -v` from `fs-api/`: T003–T005 pass and all existing Day 12 tests (`tests/test_day12.py`, `tests/test_day12_extra.py`, `test_tickets.py`) still pass unchanged (plan.md Implementation Note 4)

**Checkpoint**: Schema, migration, clock and input rejection are in place. User stories can begin.

---

## Phase 3: User Story 1 - Deadline on each ticket (Priority: P1) 🎯 MVP

**Goal**: Every ticket response includes server-computed `created_at` and `deadline = created_at + 24/48/72 h` (high/medium/low, UTC, calendar hours). A priority edit recalculates from the original `created_at`.

**Independent Test**: With a fixed clock, `POST /tickets` at `T` returns `deadline = T+24h/48h/72h`; a later `PATCH` of priority moves the deadline relative to the unchanged `created_at`, not the edit time.

### Tests for User Story 1 ⚠️

- [ ] T011 [P] [US1] [FR1] Add unit tests to `fs-api/tests/test_day13_sla.py` for `deadline_for(created_at, priority)` with fixed aware datetimes: 24/48/72 h for high/medium/low, a Friday creation crossing a weekend adds plain calendar hours, and the result is aware UTC
- [ ] T012 [P] [US1] [FR1] Add API tests to `fs-api/tests/test_day13_api.py` with the fixed clock: POST each priority at `T` returns `created_at == T` and the matching `deadline` as ISO 8601 with `+00:00`; advance the clock, PATCH priority high→low, assert `created_at` unchanged and `deadline == created_at + 72h`; `GET /tickets` items and `GET /tickets/{id}` return the same values (contracts/tickets-sla-api.md "Behaviour" rows 1–2)

### Implementation for User Story 1

- [ ] T013 [US1] [FR1] Implement `deadline_for(created_at, priority)` in `fs-api/day13/sla.py` per data-model.md `Ticket.deadline` and rule R-deadline (uses `SLA_HOURS`; data-model.md `Ticket.priority`)
- [ ] T014 [US1] [FR1] Add read-only `created_at: datetime` and `deadline: datetime` to `TicketOut` in `fs-api/day10/api.py` (data-model.md `Ticket.created_at`, `Ticket.deadline`), and implement `to_out(ticket, now) -> dict` in `fs-api/day13/sla.py` returning the ticket's existing fields plus `created_at` and `deadline_for(...)`. Depends on T013
- [ ] T015 [US1] [FR1] [FR5] Wire the clock into `fs-api/day10/api.py`: add `now: Annotated[datetime, Depends(sla.get_now)]` to `create_ticket`, `list_tickets`, `get_ticket` and `update_ticket`; `create_ticket` sets `created_at=now` on the new `Ticket` (server-only, data-model.md `Ticket.created_at`); all four return `sla.to_out(ticket, now)` (list: map over `Page.items`). `update_ticket` must never modify `created_at` (plan.md Implementation Note 3). Depends on T014

**Checkpoint**: US1 is fully functional and testable on its own via the API.

---

## Phase 4: User Story 2 - Overdue work visible (Priority: P2)

**Goal**: Each ticket response includes `overdue`: true only when status is open/in_progress and now is strictly after the deadline. Resolved/closed tickets are never overdue; a reopened ticket is re-evaluated against its original deadline.

**Independent Test**: With a fixed clock, a ticket at `now == deadline` is not overdue, at `deadline + 1µs` is overdue; resolving it clears `overdue`; reopening makes it overdue again.

### Tests for User Story 2 ⚠️

- [ ] T016 [P] [US2] [FR2] Add unit tests to `fs-api/tests/test_day13_sla.py` for `is_overdue(created_at, priority, status, now)`: equality is false, `+1µs` is true, every priority, `resolved` and `closed` always false even far past the deadline, `open` and `in_progress` true past the deadline
- [ ] T017 [P] [US2] [FR2] Add API tests to `fs-api/tests/test_day13_api.py` with the fixed clock: overdue false at the deadline and true 1µs later; agent PATCH to `resolved` and `closed` gives `overdue=false` with the deadline still present; agent PATCH back to `open` gives `overdue=true` against the original deadline; a priority PATCH can flip `overdue` either way (contracts/tickets-sla-api.md "Behaviour" rows 3–6, data-model.md "State transitions")

### Implementation for User Story 2

- [ ] T018 [US2] [FR2] Implement `is_overdue(created_at, priority, status, now)` in `fs-api/day13/sla.py` per data-model.md `Ticket.overdue` and rules R-overdue and R-closed (uses `ACTIVE_STATUSES`, `deadline_for`; data-model.md `Ticket.status`)
- [ ] T019 [US2] [FR2] Add read-only `overdue: bool` to `TicketOut` in `fs-api/day10/api.py` (data-model.md `Ticket.overdue`) and extend `to_out` in `fs-api/day13/sla.py` to include `is_overdue(...)`. Depends on T018

**Checkpoint**: US1 and US2 both work via the API.

---

## Phase 5: User Story 3 - Summary counts (Priority: P3)

**Goal**: `GET /tickets/summary` returns `{total, active, overdue, resolved_closed, as_of}` for tickets visible to the caller's role, using one SQL query and ignoring list filters and pagination. Anonymous callers get 401.

**Independent Test**: Seed tickets for two employees with mixed statuses and ages; employee sees only their counts, agent sees all; adding `status`, `priority`, `offset`, `limit` query params does not change the result; anonymous gets 401.

### Tests for User Story 3 ⚠️

- [ ] T020 [P] [US3] [FR3] [FR2] Add a unit test to `fs-api/tests/test_day13_sla.py` that inserts boundary rows (each priority at exactly the deadline, 1µs past it, and a resolved/closed past-deadline row) into a temp SQLite DB and asserts that the rows matched by `overdue_clause(now)` are exactly those where `is_overdue(...)` is true (research.md R4)
- [ ] T021 [P] [US3] [FR3] Add API tests to `fs-api/tests/test_day13_api.py`: anonymous `GET /tickets/summary` returns 401 problem+json with `WWW-Authenticate: Bearer`; employee counts cover only own tickets; agent counts cover all; `?status=closed&priority=high&offset=5&limit=1` returns identical counts; `as_of` equals the fixed clock; invariants `total == active + resolved_closed` and `0 <= overdue <= active`; matrix row `GET /tickets/summary` anon 401 / employee 200 / agent 200 (contracts/tickets-sla-api.md "New: GET /tickets/summary")

### Implementation for User Story 3

- [ ] T022 [US3] [FR3] [FR2] Implement `overdue_clause(now)` in `fs-api/day13/sla.py`: `status IN ACTIVE_STATUSES AND OR(priority == p AND created_at < now - timedelta(hours=SLA_HOURS[p]) for p)` (data-model.md `TicketSummary.overdue`; research.md R4)
- [ ] T023 [US3] [FR3] Implement `summary(db, user, now) -> dict` in `fs-api/day13/sla.py`: one `select` with `count()` and `CASE` sums, scoped to `Ticket.user_id == user.id` unless `user.role == 'agent'` (same scope as `list_tickets`), returning fields per data-model.md `TicketSummary.total`, `TicketSummary.active`, `TicketSummary.overdue`, `TicketSummary.resolved_closed`, `TicketSummary.as_of`. Depends on T022
- [ ] T024 [US3] [FR3] In `fs-api/day10/api.py`, add a `TicketSummary` response model (fields per data-model.md `TicketSummary.*`) and `@app.get('/tickets/summary', response_model=TicketSummary)` taking `db: DB, user: Current, now: Annotated[datetime, Depends(sla.get_now)]` and returning `sla.summary(db, user, now)`. Declare it **above** `@app.get('/tickets/{id}')` (plan.md Implementation Note 2). It accepts no query parameters. Depends on T023

**Checkpoint**: US1–US3 are complete on the backend. `python -m pytest -v` passes in `fs-api/`.

---

## Phase 6: User Story 4 - Deadline and overdue display (Priority: P4)

**Goal**: The ticket list and detail show `Deadline: YYYY-MM-DD HH:MM UTC` and an explicit `Overdue`/`On time` text label from server values. A summary region at the top of the list refreshes on navigation and every 30 s.

**Independent Test**: Live Playwright workflow `frontend/tests/sla.spec.ts` (quickstart.md §3, steps 1–5).

**Depends on**: US1 (deadline), US2 (overdue) and US3 (summary endpoint) backend fields.

### Tests for User Story 4 ⚠️

- [ ] T025 [P] [US4] [FR4] [FR2] [FR3] Create `fs-api/day13/seed_sla.py`, runnable as `python -m day13.seed_sla`: idempotently insert one `low`-priority `open` ticket per employee seeded by `fs-api/day12/seed.py`, with `created_at = utc_now() - timedelta(hours=73)` (research.md R10; data-model.md `Ticket.created_at`, server-side only). Skip if that employee already has a ticket with the same seed title. Read config the same way as `day12/seed.py` and print no secrets
- [ ] T026 [P] [US4] [FR4] [FR1] [FR2] [FR3] Write the live Playwright test `frontend/tests/sla.spec.ts`, reading credentials from env exactly as `frontend/tests/auth.spec.ts` does, using the selectors in contracts/ui.md "Stable selectors". Cover quickstart.md §3 steps 1–5: employee summary shows `Overdue: 1`; employee creates a high ticket whose detail shows `Deadline:` and `On time`; agent sees the seeded ticket as `Overdue`; agent resolves it, returns to Tickets, summary `Overdue` drops by 1 and the item shows `On time`; changing filters/page leaves the summary text unchanged. Do not log or screenshot credentials

### Implementation for User Story 4

- [ ] T027 [P] [US4] [FR4] In `frontend/src/lib/api.ts`, add `created_at: string; deadline: string; overdue: boolean` to `Ticket` (leave `TicketInput` unchanged), add `TicketSummary {total:number; active:number; overdue:number; resolved_closed:number; as_of:string}`, and add `utcLabel(iso: string): string` that formats to `YYYY-MM-DD HH:MM UTC` with `Intl.DateTimeFormat` and `timeZone: 'UTC'` and does no arithmetic (contracts/ui.md "Types"; research.md R9)
- [ ] T028 [P] [US4] [FR4] In `frontend/src/hooks/useResource.ts`, add an optional second argument `options?: {refreshMs?: number}`. When set, a `setInterval` triggers a background reload that does **not** clear `data` or set `loading` (previous values stay visible); clear the interval on unmount or path change. Existing callers' behaviour must not change (research.md R8)
- [ ] T029 [US4] [FR4] [FR3] Create `frontend/src/components/SlaSummary.tsx`: `useResource<TicketSummary>('/tickets/summary', {refreshMs: 30000})`, rendered as `<section aria-label="SLA summary">` with text `Total: N`, `Active: N`, `Overdue: N`, `Resolved/closed: N`; errors via the existing `Feedback` component with retry (contracts/ui.md "Summary panel"). Depends on T027, T028
- [ ] T030 [US4] [FR4] [FR1] [FR2] In `frontend/src/components/TicketList.tsx`, render `<SlaSummary/>` at the top, outside anything keyed on filters or page, and in each list item show `Deadline: {utcLabel(ticket.deadline)}` plus the text `Overdue` or `On time` from `ticket.overdue` (contracts/ui.md "Ticket list item"). Depends on T029
- [ ] T031 [P] [US4] [FR4] [FR1] [FR2] In `frontend/src/components/TicketDetail.tsx`, show the same `Deadline:` line and `Overdue`/`On time` label; confirm the ticket reloads after an agent saves a status so the label updates (contracts/ui.md "Ticket list item and ticket detail"). Depends on T027

**Checkpoint**: All four user stories work end to end.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Constitution Principle V gate (unit, API and browser tests green; focused diff; no secrets).

- [ ] T032 [FR1] [FR2] [FR3] [FR5] Run `python -m pytest -v` from `fs-api/`; all Day 12 and Day 13 tests pass
- [ ] T033 [P] [FR4] Run `npm run build` in `frontend/` (TypeScript type check and Vite build) with no errors
- [ ] T034 [FR1] [FR2] [FR3] [FR4] [FR5] Run the live workflow per quickstart.md §3 on a fresh database (`alembic upgrade head`, `python -m day13.seed_sla`, uvicorn on 8012, `npm test` through `scripts/local_env.py`); `auth.spec.ts` and `sla.spec.ts` pass
- [ ] T035 [P] [FR3] Manual spot check per quickstart.md §4: anonymous `GET /tickets/summary` returns 401 problem+json; authenticated response has `total == active + resolved_closed`
- [ ] T036 [P] [FR5] Review `git diff main` for focus and secrets: only files listed in plan.md "Source Code" changed, no existing migration edited, no `.local-training.json`, tokens or passwords in code, test output or evidence

---

## FR Traceability

| FR | Tasks |
|---|---|
| FR1 (deadline 24/48/72 h, priority edit from `created_at`) | T001, T002, T006, T007, T011–T015, T026, T030–T032, T034 |
| FR2 (overdue strict `>`, resolved/closed never, reopen) | T001, T002, T016–T020, T022, T025, T026, T030–T032, T034 |
| FR3 (role-scoped summary, filter/pagination independent, 401) | T001, T002, T020–T026, T029, T032, T034, T035 |
| FR4 (list/detail display, 30 s refresh, explicit text) | T025–T031, T033, T034 |
| FR5 (migration-time backfill, reject client SLA fields) | T002–T010, T015, T032, T034, T036 |

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup. T006 → T007 → T008; T009 is independent of T006–T008. BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational
- **US2 (Phase 4)**: Depends on Foundational and US1 (`is_overdue` uses `deadline_for`; `overdue` is added to `to_out`, created in T014)
- **US3 (Phase 5)**: Depends on Foundational only at the logic level (`overdue_clause` uses `SLA_HOURS`, `created_at`). T020's parity test needs `is_overdue` (T018), so finish US2 first or run T020 after T018
- **US4 (Phase 6)**: Depends on US1, US2 and US3 backend endpoints/fields
- **Polish (Phase 7)**: Depends on all stories

### Within Each Story

- Tests are written first and fail before implementation
- `sla.py` functions before `api.py` wiring
- Frontend types/hook before components

### Shared-file notes

- `fs-api/day13/sla.py` is edited by T006, T013, T014, T018, T019, T022, T023: run those sequentially
- `fs-api/day10/api.py` is edited by T009, T014, T015, T019, T024: run sequentially
- `fs-api/tests/test_day13_api.py` and `test_day13_sla.py` gain tests in several stories; parallel [P] markers apply across files, not within one file

### Parallel Opportunities

- Phase 1: T002 alongside T001
- Phase 2: T003, T004, T005 (three different test files) in parallel; T009 alongside T006–T008
- US1: T011 and T012 in parallel
- US2: T016 and T017 in parallel
- US3: T020 and T021 in parallel
- US4: T025, T026, T027, T028 in parallel; T031 alongside T029/T030 once T027 is done
- Polish: T033, T035, T036 in parallel with T032

---

## Parallel Example: User Story 4

```bash
# After US1–US3 backend is done, launch together:
Task: "Create fs-api/day13/seed_sla.py overdue fixture"
Task: "Write live Playwright workflow frontend/tests/sla.spec.ts"
Task: "Add Ticket SLA fields, TicketSummary and utcLabel in frontend/src/lib/api.ts"
Task: "Add optional refreshMs to frontend/src/hooks/useResource.ts"

# Then:
Task: "Create frontend/src/components/SlaSummary.tsx"
Task: "Show Deadline and Overdue/On time in frontend/src/components/TicketDetail.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1: Setup
2. Phase 2: Foundational (column, migration, clock, field rejection)
3. Phase 3: US1 (deadline on every ticket response)
4. **STOP and VALIDATE**: `python -m pytest -v` in `fs-api/`; FR1 and FR5 are satisfied through the API

### Incremental Delivery

1. Setup + Foundational → FR5 delivered
2. US1 → deadlines (FR1)
3. US2 → overdue flag (FR2)
4. US3 → summary endpoint (FR3)
5. US4 → UI and live browser test (FR4)
6. Polish → full three-layer test gate (Constitution V)

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- The client never computes SLA values and never sends `created_at`, `deadline` or `overdue` (Constitution III)
- Out of scope (do not add): business hours, holidays, escalation email, historic breach reporting, the README port 5173 fix (plan.md Note 5)
- Commit after each task or logical group
