# Resets ONLY the disposable Day 13 database (fs-api/day13_local.db) and restarts the API on :8013.
# Never touches any Day 12 database. Run from the day-13 root: powershell -File scripts/reset_day13_db.ps1
$root = Split-Path -Parent $PSScriptRoot
$py = Join-Path $root 'fs-api\.venv\Scripts\python.exe'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*day-13*' -and $_.CommandLine -like '*uvicorn*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep 2
Push-Location (Join-Path $root 'fs-api')
Remove-Item day13_local.db -ErrorAction SilentlyContinue
& $py ..\scripts\local_env.py $py -m alembic upgrade head
& $py ..\scripts\local_env.py $py ..\scripts\seed_sla.py
Start-Process -FilePath $py -ArgumentList '..\scripts\local_env.py', $py, '-m', 'uvicorn', 'day10.api:app', '--host', '127.0.0.1', '--port', '8013' -WindowStyle Hidden
Pop-Location
Start-Sleep 4
'Day 13 disposable DB reset; API restarted on 127.0.0.1:8013.'
