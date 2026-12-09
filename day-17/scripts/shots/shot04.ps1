. "$PSScriptRoot\_common.ps1"; Set-Location "$root\fs-api"
Banner 'fs-api/async_tasks routers and routes'
('modules: ' + ((Get-ChildItem async_tasks -Filter *.py | ?{ $_.Name -ne '__init__.py' } | ForEach-Object { '{0} ({1} lines)' -f $_.Name,(Get-Content $_.FullName).Count }) -join ', ')) | Write-Host
Select-String -Path async_tasks\tasks.py,async_tasks\auth.py,async_tasks\ai.py -Pattern '^@router\.(get|post|put|patch|delete)' | ForEach-Object { '{0,-10} {1}' -f $_.Filename,$_.Line.Trim() }
Banner 'python scripts\async_walkthrough.py  (async_tasks on :8019, tokens redacted)'
& $py ..\scripts\async_walkthrough.py | ForEach-Object { if($_.Length -gt 124){$_.Substring(0,124)}else{$_} }
