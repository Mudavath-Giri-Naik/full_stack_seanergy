# Day 13 – SLA tracking
Start in the day-13 folder. Use Python 3.12 and an available supported Node version. Keep existing Day 12 work untouched. Commands below are relative to current directory; use the same Python executable/venv everywhere.
1. `cd fs-api`; `python -m venv .venv`; activate it; `python -m pip install -r requirements.txt`; `python -m pip install python-docx pillow`; `python ../scripts/local_env.py python -m alembic upgrade head`; `python ../scripts/local_env.py python -m day12.seed`; `python ../scripts/local_env.py python ../scripts/seed_sla.py`; `python -m pytest -q`.
2. Backend terminal from fs-api: `python ../scripts/local_env.py python -m uvicorn day10.api:app --host 127.0.0.1 --port 8013`.
3. Frontend terminal from frontend: create .env.local with VITE_API_BASE_URL=http://127.0.0.1:8013; `npm install`; `npx playwright install chromium`; `npm run dev` (5173). Run `npm run build`; `python ../scripts/local_env.py npm test` (Windows use npm.cmd).
4. Credentials are in private .local-training.json; never print/capture them. Use seeded accounts; capture browser only after sign-in. Run SLA E2E on fresh isolated seed database; it changes ticket status. Re-seed/reset only the Day 13 disposable DB as required, never Day 12.
5. Read CLAUDE_PROMPT.md for full workflow, evidence and DOCX insertion.
