# Project instructions
Stack: Python 3.12 target (3.13 in this lab), FastAPI, uv, pytest.
Commands: python -m pytest -q --cov=tickets --cov-report=term-missing; uv run main.py.
Conventions: typed functions, dataclasses, small modules, no new dependencies without approval, synthetic data only. Review git diff before committing; keep changes within plan. Run tests after edits.

## Day 10
Read day10/spec.md before editing routes. Use SQLAlchemy 2.0 ORM and Alembic revisions; no string-interpolated SQL. Use Pydantic schemas, problem+json and isolated migrated SQLite tests. Run python -m pytest -q and export app.openapi() after changes. Never use real employee records in seeds.
