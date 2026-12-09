. "$PSScriptRoot\_common.ps1"; Set-Location $root
Banner 'Local changes vs starting package (evidence\day17-local-changes.patch)'
Get-Content evidence\day17-local-changes.patch | Select-String '^diff --git' | ForEach-Object { $_.Line }
$p=Get-Content evidence\day17-local-changes.patch; "added lines: " + ($p | ?{ $_ -match '^\+[^+]' }).Count + "   removed lines: " + ($p | ?{ $_ -match '^-[^-]' }).Count
Write-Host 'New files: scripts\async_walkthrough.py profile_search.py capture_*.ps1 shots\*.ps1 frontend\capture_browser.mjs'
Banner 'docs\PR.md (draft only - no PR opened, nothing pushed)'
Get-Content docs\PR.md -Encoding UTF8 | Where-Object { $_ -match '^(#|\*\*Status|\d\.|_None)' } | ForEach-Object { if($_.Length -gt 126){$_.Substring(0,126)+'...'}else{$_} }
Banner 'git log -1 (latest commit predates this work; nothing committed, pushed or opened as a PR)'
git log --oneline -1
