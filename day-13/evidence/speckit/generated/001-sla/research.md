# Research: SLA tracking (001-sla)

All Technical Context items were resolved from the spec, the developer-confirmed policy
(24/48/72 calendar hours, UTC, weekends counted, no holidays) and the existing code. There are no
open NEEDS CLARIFICATION items.

## R1. Store the deadline or compute it?

- **Decision**: Persist only `tickets.created_at`. Compute `deadline` and `overdue` on every read in
  `fs-api/day13/sla.py` from `created_at`, `priority`, `status` and an injected "now".
- **Rationale**: FR1 says a priority edit recalculates from the original creation time. With a
  computed value, that rule holds automatically. There is no stored deadline that a PATCH could
  forget to update. FR2's reopen rule ("re-evaluate against the original deadline") also holds
  without extra code. One `SLA_HOURS` table drives both the Python and the SQL paths (R4).
- **Alternatives considered**: A stored `deadline` column, recomputed on create and priority
  change. It allows a simple indexed `deadline < now` query, but it duplicates data and adds a way
  for the two values to disagree. The data is small (a training app), so the indexing gain doesn't
  matter.

## R2. UTC datetimes on SQLite

- **Decision**: Add a small SQLAlchemy `TypeDecorator` (`UTCDateTime`) in `fs-api/day10/db.py`.
  It stores naive UTC values, rejects naive inputs on write and attaches `timezone.utc` on read.
  The API serializes values as ISO 8601 with an explicit offset (`...+00:00`).
- **Rationale**: SQLite has no timezone-aware type. `DateTime(timezone=True)` returns naive values
  on SQLite, so subtracting them from an aware `now` raises errors or quietly mixes zones.
  Principle III requires UTC everywhere.
- **Alternatives considered**: Storing epoch integers works, but it's harder to read in the DB and
  in migrations. Storing ISO strings by hand repeats work that the TypeDecorator does once.

## R3. Deterministic clock

- **Decision**: `sla.py` exposes `utc_now()` and a FastAPI dependency `get_now()`. Endpoints take
  `now: Annotated[datetime, Depends(get_now)]`. Pure functions (`deadline_for`, `is_overdue`)
  receive `now` as an argument. Tests override `get_now` through `app.dependency_overrides`, the
  same way the Day 12 tests already override `get_db`. The ORM column default `utc_now` covers
  rows created outside the API, such as the seed script.
- **Rationale**: Principle III requires injected or fixed clocks in tests, and this approach needs
  no new library.
- **Alternatives considered**: `freezegun` or `time-machine` would add dependencies and patch
  globals. A module-level clock variable would be shared mutable state across tests.

## R4. Overdue counts in SQL for the summary

- **Decision**: `sla.overdue_clause(now)` builds
  `status IN ('open','in_progress') AND OR_(priority == p AND created_at < now - SLA_HOURS[p])`
  over the three priorities. The summary runs one `SELECT` with `count()` and `CASE` sums, scoped
  by the same role filter as `GET /tickets`. It ignores the status, priority and pagination query
  parameters.
- **Rationale**: FR3 requires counts that don't depend on pagination or filters. Strict `<`
  between `created_at` and `now - hours` is the same as `now > deadline` (FR2: equality is not
  overdue). A unit test checks the SQL clause against `is_overdue` on boundary rows.
- **Alternatives considered**: Loading every visible ticket and counting in Python is simpler but
  grows with table size. A stored deadline is rejected in R1.

## R5. Migration and backfill (FR5)

- **Decision**: New Alembic revision `day13_sla` (down_revision `day12_auth`). In
  `batch_alter_table('tickets')`, add `created_at` as nullable. Then
  `UPDATE tickets SET created_at = :migration_time WHERE created_at IS NULL` with a single
  `datetime.now(timezone.utc)` captured once per upgrade. Then alter the column to `NOT NULL` and
  add index `ix_tickets_created_at`. Downgrade drops the index and the column. Existing migrations
  aren't touched.
- **Rationale**: FR5 says to use the migration time and not invent historical dates. One captured
  value gives every legacy row the same tracking start, so tests can check it.
- **Alternatives considered**: A `server_default=CURRENT_TIMESTAMP` gives one timestamp per row
  and a naive SQLite format. Leaving the column nullable would push null handling into every
  calculation.

## R6. Rejecting client-owned SLA fields (FR5)

- **Decision**: Set `model_config = ConfigDict(extra='forbid')` on `TicketIn` and `TicketPatch`.
  Any `created_at`, `deadline` or `overdue` in a request body (and any other unknown key) returns
  the existing 422 `validation_error` problem response. `TicketOut` gets its own config so the
  output model is unaffected.
- **Rationale**: "Do not accept" means reject, not silently ignore. The existing frontend sends
  only known fields, and the Day 12 test bodies contain no extra keys.
- **Alternatives considered**: Pydantic's default `extra='ignore'` silently drops the fields. That
  is safe, but a client can't tell its value was discarded, and the spec wording points to
  rejection.

## R7. Summary endpoint shape and routing

- **Decision**: `GET /tickets/summary` returns
  `{total, active, overdue, resolved_closed, as_of}`. It must be registered **before**
  `GET /tickets/{id}`, or the `{id}:int` route catches it and returns 422. Anonymous callers get 401
  from the existing `Current` dependency.
- **Rationale**: It sits under the existing ticket resource and reuses the Day 12 auth dependency
  and role scoping unchanged.
- **Alternatives considered**: Adding the counts to the `Page` response from `GET /tickets`. That
  couples them to filters and pagination, which FR3 forbids.

## R8. Frontend refresh every 30 seconds

- **Decision**: Add an optional `refreshMs` argument to `useResource`. When it is set, a
  `setInterval` calls a background reload that keeps the previous `data` visible, so the panel
  doesn't flash to a loading state. The default behavior stays the same for existing callers. A
  new `SlaSummary` component, rendered inside `TicketList`, uses `refreshMs: 30000`. Because
  `TicketList` mounts on every navigation to the list view, the summary refreshes on navigation,
  and the interval is cleared on unmount.
- **Rationale**: This meets FR4 without new libraries, and it removes the empty-to-filled flicker
  that could make the Playwright checks flaky.
- **Alternatives considered**: A separate polling hook would duplicate the fetch, abort and error
  logic. React Query would be a new dependency.

## R9. Display: explicit text, server values only

- **Decision**: The client never does date arithmetic. It formats the server's `deadline` string
  as `YYYY-MM-DD HH:MM UTC` with `Intl.DateTimeFormat(..., {timeZone:'UTC'})` and renders the text
  `Overdue` or `On time` next to it. Color is extra decoration only.
- **Rationale**: Principle III (server owns SLA) and FR4 (explicit text, not color alone).

## R10. Live Playwright workflow needs an overdue ticket

- **Decision**: Add a local-only server-side fixture `fs-api/day13/seed_sla.py`. It is idempotent
  and inserts one low-priority ticket per seeded employee with `created_at = now - 73h`, so it is
  overdue under the real clock. The live test checks the summary counts, the deadline and overdue
  text, and that the overdue count drops after an agent resolves the overdue ticket.
- **Rationale**: Clients can't backdate tickets (R6), and the live server uses the wall clock. A
  server-side seed is the only honest way to get an overdue ticket for the browser test. It
  follows the existing `day12.seed` pattern and reads no secrets beyond what that seed already
  uses.
- **Alternatives considered**: A test-only "clock override" HTTP endpoint would add an attack
  surface and a code path that only tests use.
