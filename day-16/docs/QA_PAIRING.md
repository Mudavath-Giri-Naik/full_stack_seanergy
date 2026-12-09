# Cross-functional QA pairing
**Status: pending.** No QA-track partner has taken part yet. Actual partner name / contribution / commit: record after collaboration. Nothing below is attributed to a partner.

Five exploratory charter starting points for the QA partner to adapt and execute:
1. Authentication and role boundaries: invalid login, logout, direct cross-user API access.
2. Ticket lifecycle: create, change priority/status, close, reopen and refresh.
3. Input validation: whitespace, missing requester, invalid dates and long descriptions.
4. Triage reliability: valid response, malformed response, retry, fallback, human override.
5. SLA and state consistency: deadline boundary, role-scoped counts, pagination, refresh.

Suggested automated scenarios are in frontend/tests/day16.spec.ts. The QA partner must independently review and contribute three Playwright tests (or revisions), with attribution in the shared artifact or commits. Do not claim partner authorship of the starter tests.

## Exact tasks for the partner session
1. Partner writes five charters (mission, areas, time box, notes) in the "Partner charters" section, adapting the five starting points above.
2. Partner runs the app locally using README (fresh `fs-api/day16_local.db`, `scripts/local_env.py`), executes the charters, and logs every finding in the defect log using the agreed format.
3. Partner writes three Playwright tests or revisions (for example in `frontend/tests/qa_partner.spec.ts`) and commits them under their own git identity, or sends a patch that I commit with `Co-authored-by:` naming them.
4. I reproduce each reported defect, fix it, rerun the affected tests, and the partner records the retest result.
5. We agree one concrete handoff improvement and I complete the five-line learning note.
6. Screenshot 11: the charters, the partner's tests/commit and the defect/retest table.

## Agreed defect-report format (confirm with partner)
ID | reporter | environment | severity | preconditions | steps | expected | actual | evidence | fix commit | retest result.

## Shared defect log
Defects I found myself while running the supplied suites (reporter is me, not the partner):

| ID | reporter | environment | severity | preconditions | steps | expected | actual | evidence | fix | retest result |
|---|---|---|---|---|---|---|---|---|---|---|
| D16-01 | Girinayak (automated run) | Win 11, Chromium 1.65.2 headless, localhost, fresh day16_local.db | Medium (test defect, blocked lifecycle evidence) | Agent signed in | Run `npm run test:day16` | Lifecycle test asserts the new status | Strict-mode violation: `getByText('In progress')` also matched the `<option>` in the status select; 3/3 lifecycle runs failed in all three invocations | `evidence/local-e2e-day16-run1.txt` | Assert on the "Current status" `<strong>`; added backend check that GET /tickets/{id} returns `closed` and the same title (`evidence/e2e-fixes.diff`) | 9/9 passed in each of 3 consecutive runs (`local-e2e-day16-final-run*.txt`) |
| D16-02 | Girinayak (automated run) | same, fresh DB | Low (accessibility/product) | Agent requests AI triage | Run `tests/triage.spec.ts` | One control labelled "Category" | Two controls had the accessible name "Category" (form `#category` and AI panel `#ai-cat`), strict-mode failure | `evidence/local-e2e-inherited.txt` | Renamed AI panel label to "Suggested category", matching "Suggested priority" | 7/7 specs passed on a fresh DB (`local-e2e-all-specs-fresh-db.txt`) |

Partner-reported defects: _pending._

## Partner charters
_Pending – to be written by the partner._

## Partner Playwright contributions
_Pending – link the partner's commit or patch here._

## Five-line learning note (complete after pairing)
1. What the QA partner explored beyond my automated checks. _pending_
2. A scenario or assertion they improved. _pending_
3. How I reproduced and investigated a reported issue. _pending_
4. How the fix was verified or why no fix was required. _pending_
5. One concrete handoff improvement agreed together. _pending_
