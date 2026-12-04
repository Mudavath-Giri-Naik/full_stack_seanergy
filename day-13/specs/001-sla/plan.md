# Implementation plan
- Store created_at as UTC datetime (SQLite naive storage interpreted as UTC); derive due_at and overdue from priority/status on read.
- Alembic adds created_at, backfills migration timestamp and preserves old rows. Ticket create uses server UTC default.
- Extend TicketOut with created_at, due_at and overdue; add GET /tickets/sla-summary before dynamic ticket route. Reuse role scoping. Aggregate counts in DB using per-priority cutoff timestamps.
- React uses typed SLA fields; list summary refreshes every 30 seconds; list/detail show UTC deadline and overdue label.
- Test boundary equality, weekends, priority changes, terminal states, migration, auth scoping, pagination-independent summary and browser workflow.
- Review spec/plan/tasks with peer before approval; record actual feedback. Run tests, prepare PR and demo.
