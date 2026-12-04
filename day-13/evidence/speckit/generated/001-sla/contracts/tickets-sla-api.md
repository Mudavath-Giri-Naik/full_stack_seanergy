# API Contract: SLA fields and summary (001-sla)

Base: the existing FastAPI app `fs-api/day10/api.py`. Auth: the existing Day 12 bearer JWT
(`Current` dependency). Errors use the existing `application/problem+json` shape. All datetimes are
ISO 8601 with an explicit UTC offset, for example `2026-12-04T09:00:00+00:00`.

## Changed: `TicketOut` (returned by POST/GET/PATCH `/tickets...` and in `Page.items`)

```json
{
  "id": 7, "title": "VPN down", "description": "...", "priority": "high",
  "user_id": 1, "status": "open",
  "created_at": "2026-12-03T09:00:00+00:00",
  "deadline":   "2026-12-04T09:00:00+00:00",
  "overdue": false
}
```

Existing fields are unchanged. The three new fields are read-only and computed by the server.

## Changed: request bodies `TicketIn` (POST /tickets) and `TicketPatch` (PATCH /tickets/{id})

The accepted fields are unchanged. Unknown fields are now **rejected**. In particular, a body that
contains `created_at`, `deadline` or `overdue` returns:

```text
422 application/problem+json  {"code":"validation_error", ...}
```

Authorization order stays the same: 401 when the caller is unauthenticated, then 422 when the
body fails validation, then the existing 403 and 404 ownership checks.

## Behaviour

| Case | Result |
|---|---|
| POST high/medium/low at `T` | `created_at=T`, `deadline=T+24h/48h/72h` |
| PATCH priority at any later time | `deadline = created_at + new hours`. `created_at` doesn't change. |
| active and `now == deadline` | `overdue=false` |
| active and `now > deadline` | `overdue=true` |
| resolved or closed | `overdue=false` (the deadline is still shown) |
| reopened (to open or in_progress) | re-evaluated against the original deadline |

## New: `GET /tickets/summary`

Registered before `GET /tickets/{id}`.

- **Auth**: required. Anonymous callers get `401` (problem+json with a `WWW-Authenticate: Bearer` header).
- **Scope**: employees get their own tickets, agents get all tickets.
- **Query params**: none are used. `status`, `priority`, `offset` and `limit` are ignored if sent.

`200 application/json`:

```json
{ "total": 12, "active": 7, "overdue": 2, "resolved_closed": 5,
  "as_of": "2026-12-03T10:15:00+00:00" }
```

Invariants: `total == active + resolved_closed`, `0 <= overdue <= active`.

## Endpoint/role matrix additions (extends the Day 12 `test_endpoint_matrix`)

| Method | Path | anon | employee | agent |
|---|---|---|---|---|
| GET | /tickets/summary | 401 | 200 (own) | 200 (all) |
| POST | /tickets with `created_at` | 401 | 422 | 422 |
| PATCH | /tickets/{own id} with `deadline` | 401 | 422 | 422 |
