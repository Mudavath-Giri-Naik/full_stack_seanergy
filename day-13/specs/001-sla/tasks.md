# Tasks (traceability)
Policy confirmed by the developer on 2026-12-03 (24/48/72 calendar hours, UTC). Peer confirmation is pending (see docs/review.md).
Status reflects real execution in this repository. Evidence lives under `evidence/`.

- [x] T01 FR1/FR5: implement clock and SLA calculation in fs-api/day13/sla.py. Reviewed the supplied module and confirmed weekend and boundary behaviour (`test_weekend_is_counted_in_calendar_hours`, `test_summary_agrees_with_ticket_at_exact_boundary`). Spec Kit `/speckit-implement` also ran its own first task (T006: clock/config only) on a clean copy of the Day 12 baseline: evidence/speckit/generated/implement_T006.diff.
- [x] T02 FR5: migrate Ticket.created_at and verify legacy backfill. Upgraded a copy of the Day 12 DB: 2 tickets and 2 comments preserved, FK check clean, Day 12 original hash unchanged (evidence/run/03, 04).
- [x] T03 FR1/FR2: extend ticket response and priority update behaviour. **Fixed defect:** `created_at` was serialised without a UTC offset; it now uses `Z` like `due_at` (evidence/run/fix1_created_at_utc.diff).
- [x] T04 FR3: implement authenticated aggregate endpoint. Checked through authenticated calls: anonymous 401, agent 5/4/1/1, employee 4/3/1/1 (evidence/run/10_api_sla_check.txt).
- [x] T05 FR4: display list/detail indicators and summary. **Fixed defect:** every 30 s refresh blanked the dashboard and list (`useResource` cleared data). Previous data is now kept during a background reload (evidence/run/fix3_useResource_no_flicker.diff).
- [x] T06 FR1/FR2: unit tests for weekends, boundary and terminal states (test_day13_sla.py + test_day13_sla_edges.py).
- [x] T07 FR1–FR5: API integration, role scope and migration checks (43 backend tests pass; evidence/run/19, 20).
- [x] T08 FR4: live Playwright SLA flow, plus a new regression test for the refresh behaviour that failed before the fix and passes after (evidence/run/17, 22).
- [ ] T09 All: review changes, rerun regression, PR, demo and evidence. Regression rerun and branch are done; peer review, the LMS score and the demo are still pending.

## Spec Kit generated tasks (evidence/speckit/generated/001-sla/tasks.md)
Spec Kit generated 36 tasks (T001–T036), each labelled with FR IDs and grouped Setup → Foundational (FR5) → US1 FR1 → US2 FR2 → US3 FR3 → US4 FR4 → Polish.
Where it differs from the supplied plan, I kept the supplied plan because it preserves the existing API contracts:
- endpoint `/tickets/sla-summary` (generated: `/tickets/summary`)
- unknown request fields are ignored (generated: 422 `extra='forbid'`, which would change the Day 12 contract)
- `utcnow()` is monkeypatched in tests (generated: a `get_now` FastAPI dependency)
