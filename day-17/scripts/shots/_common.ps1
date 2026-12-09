$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$py="$root\.venv\Scripts\python.exe"
$d=Get-Content "$root\.local-training.json" | ConvertFrom-Json   # private; values are never printed
$env:AGENT_PASSWORD=$d.AGENT_PASSWORD;$env:EMPLOYEE_PASSWORD=$d.EMPLOYEE_PASSWORD;$env:SECOND_EMPLOYEE_PASSWORD=$d.SECOND_EMPLOYEE_PASSWORD
function Banner($t){Write-Host ("`n=== $t ===") -ForegroundColor Yellow}
