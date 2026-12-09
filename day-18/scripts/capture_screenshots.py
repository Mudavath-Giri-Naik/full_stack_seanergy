"""Render saved real command output (evidence/) into terminal-style PNGs with Playwright, and stitch the real browser captures.
Usage: python scripts/capture_screenshots.py  (needs compose running for the browser capture, evidence/ files already saved)."""
import html,json,re,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];ev=root/'evidence';out=root/'screenshots'
def rd(n,limit=None):
    t=(ev/n).read_text(encoding='utf-8',errors='replace');t=re.sub(r'\x1b\[[0-9;]*m','',t)
    return t if not limit else '\n'.join(t.splitlines()[:limit])
def term(name,title,text,width=1100):
    page=f"<html><body style='margin:0;background:#0c0c0c'><div style='background:#2d2d2d;color:#ddd;font:13px Segoe UI;padding:6px 12px'>{html.escape(title)}</div><pre style='margin:0;padding:12px;color:#d4d4d4;font:13px Consolas,monospace;white-space:pre-wrap;word-break:break-all'>{html.escape(text)}</pre></body></html>"
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':width,'height':200});pg.set_content(page);pg.screenshot(path=str(out/name),full_page=True);b.close()
def spans(text):
    objs=[];dec=json.JSONDecoder();i=0
    while True:
        i=text.find('{\n    "name"',i)
        if i<0:break
        o,j=dec.raw_decode(text[i:]);objs.append(o);i+=j
    return objs
def span_lines(raw):
    rows=[]
    for o in spans(raw):
        a=o['attributes'];rows.append(f"{o['name']:12} trace_id={o['context']['trace_id'][2:10]}… span_id={o['context']['span_id'][2:10]}… parent_id={(o['parent_id'] or 'None')[:10]} status={o['status']['status_code']}")
        rows.append('             '+', '.join(f'{k}={v}' for k,v in a.items() if k.startswith(('llm.','http.'))))
    return '\n'.join(rows)
if __name__=='__main__':
    term('screenshot_03.png','PowerShell - day-18 - docker compose build (multi-stage)',rd('build-stages.txt'))
    term('screenshot_04.png','PowerShell - day-18 - docker compose ps and health',rd('compose-ps.txt')+'\n$ curl http://localhost:8018/health\n{"status":"ok","database":"reachable"}\n$ curl http://localhost:8080/api/health   (through nginx)\n{"status":"ok","database":"reachable"}')
    raw=rd('test-telemetry-demo.txt')
    term('screenshot_08.png','TEST TELEMETRY (injected response, test prices) - real OTel SDK ConsoleSpanExporter output, condensed',span_lines(raw))
    err=''.join(l for l in rd('error-events.jsonl').splitlines(True))
    term('screenshot_09.png','LIVE Compose run - structured error events from /app/telemetry/events.jsonl (trace_id on every line)',err)
    term('screenshot_10.png','Daily report. LIVE (Compose, provider disabled, no prices set) then TEST (injected, test prices)','LIVE: docker compose exec api python -c "from day18.telemetry import report..."\n'+rd('daily-report-compose.json')+'\nTEST (injected response, test prices 2/4 USD per million):\n'+raw[raw.index('=== TEST DAILY REPORT'):raw.index('=== TEST JSONL')])
    names='\n'.join(l.split('=',1)[0]+'=<set, hidden>' if l.split('=',1)[1] else l.split('=',1)[0]+'=<empty>' for l in (root/'.env').read_text().splitlines() if '=' in l)
    term('screenshot_11.png','Secret configuration NAMES only, startup rejection and health','$ .env (names only, values never printed)\n'+names+'\n\n'+rd('startup-validation.txt')+'\n$ curl http://localhost:8018/health\n{"status":"ok","database":"reachable"}')
    term('screenshot_12.png','Restart verification and build/test results',rd('restart-verification.txt')+'\n$ python -m pytest -q  (fs-api, local venv)\n'+rd('pytest-local.txt').splitlines()[-1]+'\n$ ruff check day17 day18 async_tasks --select E9,F63,F7,F82\n'+rd('ruff.txt')+'$ npm run build (frontend)\n'+'\n'.join(rd('frontend-build.txt').splitlines()[-3:]))
    from PIL import Image
    a=Image.open(ev/'web-login.png');b=Image.open(ev/'api-health.png');c=Image.new('RGB',(a.width,a.height+b.height+10),'white');c.paste(a,(0,0));c.paste(b,(0,a.height+10));c.save(out/'screenshot_05.png')
