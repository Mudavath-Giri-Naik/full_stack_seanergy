. "$PSScriptRoot\_common.ps1"; Set-Location "$root\fs-api"
Banner 'profile_search.py  BEFORE (lazy chromadb import) / AFTER (startup warm + shared client + cache)'
Write-Host '--- before (evidence\profile_search_before.txt)'; Get-Content ..\evidence\profile_search_before.txt | Select-Object -Skip 3
Write-Host '--- after, live now:'; $env:EMBEDDING_MODE='fixture'; & $py ..\scripts\profile_search.py | Select-Object -Skip 3
Banner 'POST /knowledge/similar  fixture provider, warm server, 60 requests, errors counted'
Write-Host 'requests conc errors mean_ms p95_ms'
foreach($c in 10,10,10,1){ $env:BENCH_CONCURRENCY=$c; $j=& $py ..\scripts\local_env.py $py ..\scripts\benchmark.py http://localhost:8016/knowledge/similar | ConvertFrom-Json; Write-Host ('{0,8} {1,4} {2,6} {3,7} {4,6}' -f $j.requests,$j.concurrency,$j.errors,$j.mean_ms,$j.p95_ms) }
Write-Host 'Warm server (Chroma warmed at start). Single runs vary on this machine; see evidence\p95_*.txt.'
Write-Host 'Target p95 < 1500 ms. fixture = local lexical vectors (no network); OpenAI p95 NOT measured (no approved key).'
