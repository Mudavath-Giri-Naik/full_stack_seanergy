# Evidence index
Files prefixed `local-` were produced on my Windows machine (Python 3.13.18, Playwright 1.65.2). `before-refactor.txt` and `after-refactor.txt` came with the starter package (they were generated on Linux) and are kept only for comparison.

| File | What it shows |
|---|---|
| local-before-refactor.txt / local-after-refactor.txt | Same 55-test suite: 92.79% before, 92.93% after (six modules) |
| local-test_day16-run1..3.txt | test_day16.py three times, 11 passed each |
| complexity.txt | radon: suggest C(11) → B(8) |
| local-migration.txt | Alembic upgrade on a fresh SQLite DB plus seed |
| local-api-contract-check.txt | Live localhost triage/summarize contract, 401/403 checks |
| local-e2e-day16-run1..3.txt | First Playwright runs: lifecycle locator failure (D16-01) |
| local-e2e-inherited.txt | Inherited specs: duplicate "Category" label failure (D16-02) |
| local-e2e-day16-fixed-run1..3.txt, local-e2e-day16-final-run1..3.txt | 9/9 in each of three consecutive invocations, after the fixes |
| local-e2e-all-specs-fresh-db.txt | All four spec files, 7 passed, fresh DB |
| playwright-report-day16/, playwright-report-all-specs/ | Playwright HTML reports |
| coverage-html/, coverage.xml | Final coverage reports |
| local-build.txt | Production build |
| refactor.diff, e2e-fixes.diff | Code diffs (`*.before-fix.*` are the pre-fix copies) |
| Day_16_Hands_On.template-original.docx | The original report template, before I rewrote it |
