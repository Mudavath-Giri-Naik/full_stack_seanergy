import csv,json,sys,statistics,time,os
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'fs-api'))
from day14.service import approved,provider,suggest
approved()
if provider() not in ('openai','anthropic','gemini'): raise SystemExit('Configure an approved live provider first.')
rows=[]
pause=float(os.getenv('EVAL_PAUSE_S','0'))  # spacing between cases for free-tier rate limits; not part of measured latency
for n,case in enumerate(json.loads((root/'scripts/evaluation_cases.json').read_text())):
 if n and pause: time.sleep(pause)
 r=suggest(case['title'],case['description']); pred=(r['suggestion'] or {}).get('category','');m=r['metrics']; row={'id':case['id'],'expected_category':case['expected_category'],'predicted_category':pred,'correct':pred==case['expected_category'],'mode':r['mode'],**m};rows.append(row);print(row,flush=True)
p=root/'evidence/evaluation.csv';p.parent.mkdir(exist_ok=True)
with p.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'cases':len(rows),'category_accuracy_pct':100*sum(r['correct'] for r in rows)/len(rows),'valid_pct':100*sum(r['valid'] for r in rows)/len(rows),'mean_latency_ms':round(statistics.mean(r['latency_ms'] for r in rows),1),'known_input_tokens':sum(r['input_tokens'] for r in rows),'known_output_tokens':sum(r['output_tokens'] for r in rows),'manual_fallbacks':sum(r['mode']=='manual' for r in rows)}
summary['meets_accuracy_and_validity_targets']=summary['category_accuracy_pct']>=80 and summary['valid_pct']>=95
(root/'evidence/evaluation-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
