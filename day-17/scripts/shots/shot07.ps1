. "$PSScriptRoot\_common.ps1"; Set-Location "$root\fs-api"
$env:EMBEDDING_MODE='fixture'
Banner 'pytest tests/test_day17.py -v -rs   (test_chroma must PASS, not skip)'
& $py ..\scripts\local_env.py $py -m pytest tests/test_day17.py -v -rs -p no:cacheprovider 2>&1 | Select-String -Pattern 'PASSED|FAILED|SKIPPED|passed|failed|skipped' | ForEach-Object { $_.Line }
Banner 'POST /knowledge/similar (agent token; EMBEDDING_MODE=fixture, lexical stand-in)'
& $py -c @"
import os,httpx
b='http://localhost:8016'
t=httpx.post(b+'/token',data={'username':'agent@example.test','password':os.environ['AGENT_PASSWORD']}).json()['access_token']
q='VPN connection drops every few minutes'
r=httpx.post(b+'/knowledge/similar',headers={'Authorization':'Bearer '+t},json={'query':q})
print('query:',q,'-> HTTP',r.status_code)
for i in r.json()['items']: print('  #%-3d cosine=%.4f  %s'%(i['id'],i['score'],i['title']))
r=httpx.post(b+'/knowledge/similar',json={'query':q});print('no token -> HTTP',r.status_code)
"@
