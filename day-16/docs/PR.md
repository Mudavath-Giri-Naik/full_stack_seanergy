# Day 16 – Test pyramid and safe triage refactor
**Not opened.** This PR description is prepared locally; a PR will only be created with repository owner approval.

## Changes
- Isolated in-memory SQLite fixture, /tasks CRUD and authorization tests, mocked /summarize and triage tests (`fs-api/tests/test_day16.py`).
- Extracted reply validation (`validate_suggestion`) and retry classification (`should_retry`) from `suggest()` in `fs-api/day14/service.py`. Return shape, retry policy, masking, token metrics and manual fallback are unchanged. `suggest` complexity C(11) → B(8).
- Three browser flows in `frontend/tests/day16.spec.ts`. Fixed an ambiguous status locator and added a backend check that the closed status is persisted.
- Renamed the AI triage panel's "Category" label to "Suggested category" so the ticket form's Category control has a unique accessible name (fixes inherited `triage.spec.ts`).
- Capture/verification helpers: `scripts/run_prerefactor.ps1`, `scripts/check_api_contract.py`, `scripts/capture_terminal.ps1`, `scripts/compose_screenshots.py`, `frontend/capture_screens.mjs`.

## Evidence (local Windows run)
- pytest, same suite and scope: 55 passed before (92.79%) and after (92.93%) across day10.api, day10.db, day12.security, day13.sla, day14.service, day14.routes. Live provider branches in `service.call()` (lines 27-41) and `routes.py` 38-47 are not covered.
- Playwright: `npm run test:day16` (repeat-each=3) passed 9/9 in three consecutive invocations; all four spec files passed 7/7 on a fresh seeded DB.
- Alembic upgrade to `day14_category` on a fresh SQLite DB; production build passes.
- See `evidence/` and `evidence/refactor.diff`, `evidence/e2e-fixes.diff`.

## Review
- Copilot and Cursor reviews: pending (see `docs/AI_REVIEW.md`).
- QA partner contributions: pending (see `docs/QA_PAIRING.md`).
- Human reviewer approval: pending.
