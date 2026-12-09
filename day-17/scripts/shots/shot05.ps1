. "$PSScriptRoot\_common.ps1"; Set-Location "$root\fs-api"
Banner 'scripts\benchmark.py  60 requests, concurrency 10, same machine, same server'
$tok=& $py -c "import os,httpx;print(httpx.post('http://localhost:8019/token',data={'username':'agent@example.test','password':os.environ['AGENT_PASSWORD']}).json()['access_token'])"
$rows=foreach($u in 'benchmark/before','benchmark/after','benchmark/before','benchmark/after','tasks'){
  $env:BENCHMARK_TOKEN=$(if($u -eq 'tasks'){$tok}else{''})
  $j=& $py ..\scripts\benchmark.py "http://localhost:8019/$u" | ConvertFrom-Json
  [pscustomobject]@{endpoint="/$u";requests=$j.requests;conc=$j.concurrency;errors=$j.errors;mean_ms=$j.mean_ms;p95_ms=$j.p95_ms}}
Write-Host 'endpoint           requests conc errors mean_ms p95_ms'; $rows | ForEach-Object { Write-Host ('{0,-18} {1,6} {2,4} {3,6} {4,7} {5,7}' -f $_.endpoint,$_.requests,$_.conc,$_.errors,$_.mean_ms,$_.p95_ms) }
Write-Host '/benchmark/before: time.sleep(.05) blocks the event loop; /benchmark/after: await asyncio.sleep(.05) yields.'
Write-Host 'Controlled waits - not a claim that DB query optimisation produced the difference.'
Write-Host '/tasks = real authenticated endpoint (token auth + SQLite lookup + list), measured as-is.'
