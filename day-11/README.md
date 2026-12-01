# Day 11 — Frontend engineering
Run the bundled Day 10 backend and React frontend in separate terminals. Use a fresh local practice database, not a production database.

Backend (from fs-api): Python 3.12+; create and activate a virtual environment; `python -m pip install -e .` (if editable packaging fails, install the dependencies listed in pyproject.toml directly); `python -m alembic upgrade head`; `python -m day10.seed`; `python -m uvicorn day10.api:app --host localhost --port 8000`.

Frontend (from frontend): `npm install`; copy `.env.example` to `.env.local`; `npm run build`; `npm run dev`. Browse http://localhost:5173. In another terminal run `npx playwright install chromium` and `npm test`. Use Chrome DevTools Lighthouse Accessibility or the installed Lighthouse CLI with Chrome installed. See CLAUDE_PROMPT.md for the full workflow.
