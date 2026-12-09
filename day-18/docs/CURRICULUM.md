# Day 18 | 01 FullStack | FS10
Source: original workbook rows 158–163

## GitHub Actions CI
Inspect .github/workflows/day18-ci.yml. For a standalone repo it works at root; if copying into full_stack_seanergy/day-18, move workflow to repository root .github/workflows and change paths/working-directory to day-18; verify YAML. Install dependencies, run Ruff, pytest, npm build, docker build. With user permission push a branch and open PR; capture real Actions jobs. Configure required verify check in branch protection/ruleset with authorization, show failing test blocks merge on a disposable branch, restore and rerun. If GitHub access unavailable report local CI only.
## Multi-stage Docker and Compose
Generate .env using scripts/create_env.py; never display values. Review uv multi-stage backend, frontend nginx and postgres compose. docker compose up -d --build; docker compose ps; docker compose exec api python -m day12.seed; inspect /health, login and ticket CRUD on http://localhost:8080. Check API logs and persistence across docker compose restart. Use only local/test data. Validate migration and health failures with a separate disposable environment; no destructive volume deletion.
## Cloud deployment
Follow docs/CLOUD.md. With explicit approval and permitted subscription/budget, deploy to Azure Container Apps or equivalent; configure secret references, Postgres TLS, web routing and health probes, HTTPS and custom domain if authorized. Record actual public URL, revision/health and logs. If no authorized cloud access, finish local Compose and report cloud exercise not run (the main lab permits local compose).
## OpenTelemetry design
Read docs/OBSERVABILITY.md and sketch API request -> LLM call child span, request counters/histogram, token counters and LLM latency histogram, structured logs with trace_id. Explain trace vs log, cost estimates and privacy. Use actual OTel SDK export, not fabricated trace JSON.
## Ship the app: traces and metrics
Run day18.app:app or Compose. Login as support agent and call /ai/triage or /summarize using approved live provider, then inspect console spans with shared trace_id, parent id, latency and input/output token attributes. Without keys, run tests/test_day18.py using controlled injected responses; label test telemetry separately from live. Generate genuine error requests and successful requests. Check logs and authenticated /ops/daily, or use runbook JSON report command, showing errors, p95, token totals and UTC daily known estimated cost and unknown cost count. Set verified model price env variables, never assume zero. Current scope is triage/summarize only; streaming chat and embeddings not counted. Verify data contains no credentials/prompts.
## Runbook and secrets
Show env names (not values), startup rejects missing configuration, health reports DB reachable, restart/recovery and log location. Review docs/RUNBOOK.md. Document cloud vs local status and actual CI and image build. Answer four knowledge questions from checklist. Capture output, review source, open PR only with permission.

## Learning references
GitHub Actions Tutorial for Beginners | https://www.youtube.com/watch?v=0PbxpIao_EU
FastAPI course – Docker deployment | https://www.youtube.com/watch?v=iukOehU5aF4
OpenTelemetry Crash Course | https://www.youtube.com/watch?v=_VpBU0tynoM

## Knowledge check
1. Why multi-stage Docker builds? Smaller safer runtime images without build tools.
2. Health endpoint? App and critical DB dependencies reachable.
3. Trace vs log? Trace follows request across services with timing; log is discrete event.
4. Missing env on deployment? Validate config at startup and document required variables.