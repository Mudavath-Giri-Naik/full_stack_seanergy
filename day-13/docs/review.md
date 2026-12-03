# Peer review record
Review spec, plan, tasks, SLA policy, security and tests with a peer before approval. Record the actual reviewer, date, feedback, decisions and changes here. Do not invent approval.

| Item | Status (2026-12-03) |
|---|---|
| SLA policy 24/48/72 calendar hours | Confirmed by me (developer) before plan/tasks generation. **Peer confirmation pending.** |
| Peer review of spec/plan/tasks and code | **Pending.** No reviewer has looked at it yet. |
| Reviewer rubric score (LMS) | **Pending.** No score recorded. |
| Feedback received / changes made from feedback | None yet. |

Reviewer: _pending_ · Date: _pending_ · Feedback: _pending_ · Decision: _pending_

# PR draft
See docs/PR.md (full description). Branch: `feature/day13-sla`.

# Three-minute demo
0:00–0:40: Explain the spec and the priority deadlines (24/48/72 calendar hours, UTC, strictly after the deadline counts as overdue).
0:40–1:30: Show the agent dashboard (Total 5 / Active 4 / Overdue 1 / Completed 1) and the overdue VPN ticket.
1:30–2:15: Resolve the overdue ticket, then go back to the list; the dashboard refreshes to Overdue 0.
2:15–3:00: Show the employee view (4 own tickets, Ravi's hidden), the anonymous 401, and the green pytest/Playwright runs.

# Five-minute reviewer walkthrough
FR-to-task traceability (specs/001-sla/tasks.md and the Spec Kit generated task list), migration backfill on a copy of the Day 12 DB,
the calculation in `day13/sla.py` and the matching SQL in `/tickets/sla-summary`, access scoping, UI, tests and the two defects I fixed.
Why priority edits don't reset `created_at`: the SLA clock measures time since the employee reported the issue; resetting it would let a
priority change hide a breach. Why counts are role-scoped: the summary must not leak how many tickets other employees have.

# Two questions about AI-generated parts
1. The Spec Kit plan proposed `extra='forbid'` (422 on unknown fields) and a `/tickets/summary` path. Why did I keep the supplied
   `/tickets/sla-summary` and ignore unknown fields instead? (Answer: both generated choices would break the existing Day 12 API contract and
   frontend; the constitution says to preserve contracts. FR5 is still met because `created_at` is never read from the request body.)
2. The overdue rule is implemented twice: in `is_overdue()` (Python) and as SQL cutoffs in the summary. How do I know they agree?
   (Answer: `test_summary_agrees_with_ticket_at_exact_boundary` pins the clock at the deadline and 1 µs later, and
   `test_summary_independent_of_pagination_and_filters` checks that the per-ticket overdue flags add up to the summary count.)

Rubric: spec 20%, functionality 30%, tests 20%, code quality 15%, AI usage and verification 15%. The reviewer records the actual score and feedback in the LMS; no criterion may be below 3, the overall score must be at least 75% and all tests green. Resubmit within two days if needed.
