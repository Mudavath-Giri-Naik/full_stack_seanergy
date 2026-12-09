. "$PSScriptRoot\_common.ps1"; Set-Location "$root\fs-api"
Banner 'python scripts\evaluate.py   (API http://localhost:8016, EMBEDDING_MODE=fixture - lexical, NOT semantic)'
$env:EMBEDDING_MODE='fixture'; $env:API_URL='http://localhost:8016'
& $py ..\scripts\local_env.py $py ..\scripts\evaluate.py | Select-String 'expected_title_hits|queries|mode|p95' | ForEach-Object { $_.Line.Trim() }
Banner 'evidence\retrieval.csv  (top-3 titles; manual_relevant is for the human reviewer)'
& $py -c @"
import csv,json
rows=list(csv.DictReader(open('../evidence/retrieval.csv',encoding='utf-8')))
print('%-2s %-37s %-16s %-5s %-4s %-8s %s'%('#','query','expected','hit','ms','manual','top-3 returned titles'))
for n,r in enumerate(rows,1):
    t=', '.join(x['title'] for x in json.loads(r['returned']))
    print('%-2d %-37s %-16s %-5s %-4d %-8s %s'%(n,r['query'][:37],r['expected_title'],r['expected_in_top3'],float(r['latency_ms']),r['manual_relevant'] or '(blank)',t))
print('expected-title hits:',sum(r['expected_in_top3']=='True' for r in rows),'/ 10   manual relevant:',sum(r['manual_relevant'].lower()=='yes' for r in rows),'/ 10 (pending human review)')
"@
