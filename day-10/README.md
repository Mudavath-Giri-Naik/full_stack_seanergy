# Day 10 - Backend API engineering and persistence
The Day 9 files remain at the repository root. Day 10 is in `day10/`.

## Run locally (Python 3.12 or later)
```sh
uv sync
uv run alembic upgrade head
uv run python -m day10.seed
uv run uvicorn day10.api:app --reload
```
Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/openapi.json.
In another terminal:
```sh
uv run python -m day10.demo crud
uv run python -m day10.demo errors
uv run python -m day10.demo tickets
uv run python -m pytest -q
```
For the original in-memory CRUD exercise:
```sh
uv run uvicorn day10.memory:app --port 8001
# another terminal
uv run python -m day10.demo_memory
```
Swagger UI loads its JS/CSS from a CDN; an internet-connected browser is needed for the default UI. All routes can also be exercised over HTTP using the scripts above. Use `DATABASE_URL=sqlite:///other.db` to switch SQLite files; run migrations before use. Never run tests against a production database. Tests apply migrations to a separate temporary SQLite database. The seed uses reserved example.test email addresses. The schema contract is in day10/spec.md, generated OpenAPI in openapi.json, and execution evidence in evidence/. Authentication and stricter workflow authorization are later training topics.
