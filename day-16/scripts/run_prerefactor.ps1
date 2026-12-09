# Runs the same pytest suite and coverage scope against the baseline triage file, then always restores the current file.
# Run from day-16\fs-api with the day-16 venv.
$ErrorActionPreference='Stop'
$backup=Join-Path $env:TEMP 'day16_service_current.py'
Copy-Item day14\service.py $backup -Force
try {
  Copy-Item ..\reference\triage_before.py day14\service.py -Force
  Write-Host 'Baseline reference/triage_before.py swapped in temporarily' -ForegroundColor Yellow
  ..\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider -W ignore::DeprecationWarning --cov=day10.api --cov=day10.db --cov=day12.security --cov=day13.sla --cov=day14.service --cov=day14.routes --cov-report=term-missing --cov-fail-under=80
} finally {
  Copy-Item $backup day14\service.py -Force
  $same=(Get-FileHash day14\service.py).Hash -eq (Get-FileHash $backup).Hash
  Write-Host "Refactored day14/service.py restored: $same" -ForegroundColor Green
}
