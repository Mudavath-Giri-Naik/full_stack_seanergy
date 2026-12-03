# SLA tracking
## Stories and acceptance criteria
US1 / FR1: As an employee I want a deadline on each ticket. Given a newly created ticket, when priority is high/medium/low, then its deadline is creation time + 24/48/72 hours respectively, UTC. Calendar hours include weekends. Priority edits recalculate from original creation time, never from edit time.
US2 / FR2: As an agent I want overdue work visible. Given an open or in-progress ticket, when current UTC time is strictly greater than deadline, then overdue=true. At equality it is not overdue. Resolved/closed tickets are never overdue; reopening re-evaluates against original deadline.
US3 / FR3: As a user I want summary counts. Show total, active, overdue and resolved/closed counts for all tickets visible to my role, independent of list pagination/filters. Employees see only their tickets; agents see all. Anonymous access returns 401.
US4 / FR4: Show deadline and overdue status on ticket list/detail. Refresh summary on navigation and every 30 seconds while list is open; use server calculations and explicit text, not color alone.
FR5: Existing tickets without creation timestamps receive migration time as their tracking start. Do not invent historical dates. Do not accept client-owned creation/deadline fields.
NFR: Keep existing auth, filters, pagination and comments. Deterministic unit tests, API integration tests and one live Playwright workflow. No secret output. No new external service.
Out of scope: business-hours calendars, holidays, escalation email, historic breach reporting.
