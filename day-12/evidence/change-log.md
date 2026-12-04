# Day 12 change log (actual changes made during execution, 2026-12-01)

1. Environment: Python 3.12.16 venv at fs-api/.venv (uv-managed interpreter); Node v24.15.0 (Node 22 not installed; used what is present).
2. Port conflict: 5173 is held by the unrelated Day 11 Vite dev server (PID 14308) and 8000 by the Day 10 API. I did not stop them.
   Day 12 frontend moved to **5174** (frontend/package.json dev script, frontend/playwright.config.ts baseURL) and the
   CORS allowlist in fs-api/day10/api.py changed from 5173 to 5174 (still an explicit allowlist, no wildcard). API stays on 8012.
3. Tests added: fs-api/tests/test_day12_extra.py (6 tests: forged/alg-none/wrong-aud/iss/secret tokens, escalation attempts, list scoping+filters, legacy rows, no password fields, 404s) and 2 Playwright tests in frontend/tests/auth.spec.ts (comment author, direct-API denial). No defects were found in the starter authorization code; no expected status was changed.
4. Dependency remediation: `npm audit` on the current frontend reported 30 vulns (10 high, 20 moderate), all reaching the tree through the dev-only `lighthouse@12.8.2` (not imported by app code, build or tests). Upgraded to `lighthouse@^13.6.0` (outside the vulnerable range <=13.4.0; major bump, no `audit fix --force`). Re-audit: 0 vulnerabilities. Build + Playwright + pytest re-run afterwards.
5. Bandit B105 (Low) on fs-api/day10/api.py:107 ('bearer' token_type literal) triaged as a false positive; left in the report, no `# nosec` added.
