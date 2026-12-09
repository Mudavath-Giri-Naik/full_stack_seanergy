# Day 18 – CI/CD, Deployment & Observability

From project root, install Docker Desktop/Compose, Python and Node. `python scripts/create_env.py` then `docker compose up -d --build`; `docker compose ps`; `docker compose exec api python -m day12.seed`; visit http://localhost:8080 and http://localhost:8018/health. Use credentials privately from .env. See docs/RUNBOOK.md and docs/CLOUD.md. For local Python tests create venv and pip install -r fs-api/requirements.txt; cd fs-api; python -m pytest -q. Frontend build from frontend: npm install, npm run build. For API-only local run use scripts/local_env.py and migrate first, then uvicorn day18.app:app --port 8018; avoid port conflict with Compose. For deployment evidence prefer Compose.

Read docs/CURRICULUM.md and CLAUDE_PROMPT.md.
