# Architecture map
React screens → typed fetch client (Bearer token) → FastAPI → SQLAlchemy → SQLite.
Authentication: day12/security.py Current validates JWT; day10/api.py uses owner/agent and list scopes. React hides controls but never enforces server security.
SLA: day13/sla.py computes UTC deadline from original created_at and priority. TicketOut serializes due_at and overdue. GET /tickets/sla-summary counts role-visible records independent of pagination.
Migration: day13_sla adds created_at; existing records start tracking at migration time. No historical dates invented.
UI: frontend/src/components/Sla.tsx shows summary and deadlines; TicketList and TicketDetail embed it. TicketList refreshes every 30 seconds.
Tests: fs-api/tests/test_day13_sla.py covers policy and API; frontend/tests/sla.spec.ts covers agent resolution; existing auth tests remain.
