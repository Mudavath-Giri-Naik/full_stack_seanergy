import os,json,csv,time,math
from pathlib import Path
import httpx
root=Path(__file__).resolve().parents[1];base=os.getenv('API_URL','http://localhost:8016')
with httpx.Client(timeout=30) as c:
    token=c.post(base+'/token',data={'username':'agent@example.test','password':os.environ['AGENT_PASSWORD']});token.raise_for_status();headers={'Authorization':'Bearer '+token.json()['access_token']}
    rows=[]
    for item in json.loads((root/'docs/evaluation_queries.json').read_text()):
        start=time.perf_counter();r=c.post(base+'/knowledge/similar',headers=headers,json={'query':item['query']});ms=(time.perf_counter()-start)*1000
        hits=r.json().get('items',[]) if r.is_success else []
        rows.append({**item,'http':r.status_code,'returned':json.dumps(hits),'expected_in_top3':any(x['title']==item['expected_title'] for x in hits),'latency_ms':round(ms,2),'manual_relevant':'','review_notes':''})
    out=root/'evidence/retrieval.csv';out.parent.mkdir(exist_ok=True)
    with out.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps({'expected_title_hits':sum(x['expected_in_top3'] for x in rows),'queries':len(rows),'p95_ms':sorted(x['latency_ms'] for x in rows)[math.ceil(.95*len(rows))-1],'mode':os.getenv('EMBEDDING_MODE','disabled'),'manual_judgment':'Review CSV and fill manual_relevant; title hit is not manual relevance'},indent=2))
