# Data Model: SLA tracking (001-sla)

## Ticket (existing table `tickets`, extended)

| Field | Type | Stored? | Source | Notes |
|---|---|---|---|---|
| id, title, description, user_id | unchanged | yes | existing | |
| priority | `'low' \| 'medium' \| 'high'` | yes | client (validated) | Editable. A change recalculates the deadline from `created_at`. |
| status | `'open' \| 'in_progress' \| 'resolved' \| 'closed'` | yes | agent only (Day 12 rule) | |
| **created_at** | `UTCDateTime`, NOT NULL, indexed | **yes (new)** | **server only** | Set from the injected clock on `POST /tickets`. The ORM default `utc_now` covers seeds. Legacy rows get the migration time. Never changes after insert. |
| **deadline** | aware UTC datetime | no (computed) | `sla.deadline_for(created_at, priority)` | `created_at + SLA_HOURS[priority]` |
| **overdue** | bool | no (computed) | `sla.is_overdue(created_at, priority, status, now)` | |

### SLA policy (constant in `fs-api/day13/sla.py`)

```text
SLA_HOURS = {high: 24, medium: 48, low: 72}   # calendar hours, UTC, weekends counted, no holidays
ACTIVE_STATUSES = {open, in_progress}
```

### Validation and rules

- **V1** `created_at`, `deadline` and `overdue` are never accepted in request bodies. `TicketIn`
  and `TicketPatch` use `extra='forbid'`, so these fields return 422 `validation_error`.
- **V2** `UTCDateTime` rejects naive datetimes on write and always returns `tzinfo=UTC` on read.
- **R-deadline** `deadline = created_at + timedelta(hours=SLA_HOURS[priority])`. Nothing else
  feeds into it: not the edit time, not the status.
- **R-overdue** `overdue = status ∈ ACTIVE_STATUSES and now > deadline` (strict). At equality the
  ticket is not overdue.
- **R-closed** A `resolved` or `closed` ticket always has `overdue = false`. Its deadline is still
  reported.

### State transitions (overdue only; status rules are unchanged from Day 12)

```text
            now > deadline                 agent sets resolved/closed
 [active, on time] ───────────▶ [active, overdue] ─────────────────▶ [inactive, overdue=false]
        ▲                                                               │
        └──────── agent sets open/in_progress (reopen): re-evaluated ───┘
                  against the ORIGINAL deadline, so it may come back overdue
```

A priority PATCH moves the deadline (computed from the unchanged `created_at`) and can switch
`overdue` either way.

## TicketSummary (computed, not stored)

| Field | Definition (over tickets visible to the caller's role) |
|---|---|
| total | count of all visible tickets |
| active | status ∈ {open, in_progress} |
| overdue | active and `now > deadline` (same rule as R-overdue, evaluated in SQL by `sla.overdue_clause(now)`) |
| resolved_closed | status ∈ {resolved, closed} |
| as_of | the `now` used for the calculation (UTC) |

Scope: employees see `user_id == caller.id`, agents see all rows. List filters (`status`,
`priority`) and pagination (`offset`, `limit`) never apply. Invariant: `total = active + resolved_closed`
and `overdue ≤ active`.

## Migration `day13_sla` (down_revision `day12_auth`)

1. Add `tickets.created_at` (nullable).
2. Backfill `NULL` rows with one `migration_time = datetime.now(UTC)`, captured once.
3. Make the column `NOT NULL` and create `ix_tickets_created_at`.
4. Downgrade drops the index, then the column.

Existing revisions are not changed.
