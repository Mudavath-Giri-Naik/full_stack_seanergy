FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN uv venv /opt/venv && uv pip install --python /opt/venv/bin/python -r requirements.txt
FROM python:3.12-slim-bookworm AS runtime
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY . .
RUN useradd --create-home appuser && mkdir -p /app/telemetry && chown -R appuser:appuser /app/telemetry
USER appuser
EXPOSE 8000
CMD ["sh","-c","python -m alembic upgrade head && exec uvicorn day18.app:app --host 0.0.0.0 --port 8000"]
