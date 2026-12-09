# Day 16 – Automated testing and AI-assisted refactoring
Based on the Day 14 secured ticket application, rather than Parley, because Day 16 specifically targets /tasks and the ticket triage module. No provider credentials are needed.

## Setup (Windows PowerShell, from day-16)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r fs-api/requirements.txt python-docx pillow
cd fs-api
python -m pytest -q --cov=day10.api --cov=day10.db --cov=day12.security --cov=day13.sla --cov=day14.service --cov=day14.routes --cov-report=term-missing --cov-report=html:../evidence/coverage-html --cov-report=xml:../evidence/coverage.xml --cov-fail-under=80
python ../scripts/local_env.py python -m alembic upgrade head
python ../scripts/local_env.py python ../scripts/seed_sla.py
python ../scripts/local_env.py python -m uvicorn day10.api:app --host 127.0.0.1 --port 8000
```
In another terminal, activate the same venv, enter frontend, copy .env.example to .env.local, then run:
```powershell
npm install
npx playwright install chromium
npm run build
npm run dev
```
In a third terminal from frontend with venv active:
```powershell
python ../scripts/local_env.py npm.cmd run test:day16
```
For macOS/Linux use source .venv/bin/activate and npm instead of npm.cmd. The three new browser flows run three times. Use a fresh disposable day16_local.db for the inherited SLA test (which changes seed state). Do not delete any previous day's DB. Run against localhost only; adjust API URL, CORS and Playwright base URL together if ports conflict. Provider calls are disabled by local_env.py. Training passwords are generated privately in .local-training.json. Do not screenshot passwords or bearer tokens.

The baseline triage file is reference/triage_before.py. To reproduce the pre-refactor run, back up the current file, replace fs-api/day14/service.py temporarily with the baseline, run the same tests, then restore the current file even on failure. Compare reports and evidence/refactor.diff. Use the same tests both times. Coverage scope explicitly includes the six deployed application modules; migrations, standalone exercises and live provider network branches are not treated as verified by these results.

Helpers added during the Day 16 run: `scripts/run_prerefactor.ps1` (baseline run with guaranteed restore), `scripts/check_api_contract.py` (live contract check; run through local_env.py, never prints secrets), `scripts/capture_terminal.ps1`, `frontend/capture_screens.mjs` and `scripts/compose_screenshots.py` (real screenshot capture), `scripts/build_report.py` (report generation). Outstanding manual items are listed in docs/MANUAL_STEPS.md; results are indexed in evidence/README.md.

See CLAUDE_PROMPT.md for review, QA pairing, screenshot mapping and Word report completion.
