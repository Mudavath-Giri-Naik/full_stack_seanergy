# Day 14 – LLM API integration

Day 13 secured ticket application extended with structured ticket triage, category migration, manual fallback and streaming chat. The included `chat-sdk` app is a separate localhost-only exercise for Vercel AI SDK `streamText` and `useChat`.

## Local setup
Use Python 3.12, Node 22+, and an approved provider. From `day-14`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r fs-api/requirements.txt python-docx pillow
cd fs-api
python -m pytest -q
python ../scripts/local_env.py python -m alembic upgrade head
python ../scripts/local_env.py python ../scripts/seed_sla.py
```
Set provider environment variables **privately**, only after confirming company approval. `LLM_PROVIDER=openai` or `anthropic`, `LLM_APPROVED=1`, `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`, `OPENAI_MODEL` / `ANTHROPIC_MODEL`. Set keys through your own private shell or secret store; do not paste them into chat or screenshots. Without these variables the app uses the manual fallback. The live exercises use both providers separately and incur usage charges; obtain approval first.

```powershell
# In fs-api, keep the provider disabled for the local regression run:
$env:LLM_APPROVED = '0'
$env:LLM_PROVIDER = 'disabled'
python ../scripts/local_env.py python -m uvicorn day10.api:app --host 127.0.0.1 --port 8000
# In a separate terminal from day-14/frontend:
npm install
# .env.local: VITE_API_BASE_URL=http://127.0.0.1:8000
npm run dev
# in separate terminal with same venv:
npx playwright install chromium
npm run build
python ../scripts/local_env.py npm.cmd test
```
On macOS/Linux use `source .venv/bin/activate` and `npm` in place of `npm.cmd`. If ports conflict, choose unused ports, set `DAY14_FRONTEND_ORIGIN` in the FastAPI and Playwright shells, adjust the Vite port, and set `VITE_API_BASE_URL` to the API origin. Do not stop unrelated servers. Local training login credentials are privately generated in `.local-training.json`; use `agent@example.test` and the corresponding password from that file, never show it in screenshots. The fixture file and databases are excluded from Git. After the regression run, restart the Day 14 API with the approved provider settings for live evidence capture.

### Gemini provider
Put `GEMINI_API_KEY` (or `GEMINI_API_KEY1`, `GEMINI_API_KEY2`, …) in the gitignored `day-14/.env`; `scripts/local_env.py` loads it without printing it. On a 401/403/429 the service moves to the next key. Then set `LLM_APPROVED=1`, `LLM_PROVIDER=gemini`, `GEMINI_MODEL=gemini-3-flash-preview` and run commands through `python scripts/local_env.py …`. `python scripts/exercises.py gemini` runs the single-call exercise; `EVAL_PAUSE_S=5` spaces evaluation calls for free-tier limits. The `chat-sdk` app uses `@ai-sdk/google` when `LLM_PROVIDER=gemini`.

## Exercises from project root
```text
python scripts/exercises.py anthropic
python scripts/exercises.py openai
python scripts/exercises.py emails
python scripts/exercises.py sync
python scripts/exercises.py async
python scripts/evaluate.py
```
The evaluation uses 20 labeled fictional support tickets and writes CSV and JSON to evidence/. All 20 cases count toward both validity and accuracy; unavailable calls count as failures. Token totals count reported usage only, so failed calls can incur unreported costs. For the Vercel exercise, run `npm install` and `npm run dev` in `chat-sdk` with approved OpenAI configuration and open http://127.0.0.1:3000. This exercise must not be exposed to a network. Review dependency advisories before running. 

Use `screenshots/Capture_Instructions.md` for the capture steps and `CLAUDE_PROMPT.md` for the full exercise requirements. Local verification logs are in `evidence/`.
