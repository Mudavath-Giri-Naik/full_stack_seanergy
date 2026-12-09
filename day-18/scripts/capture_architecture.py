"""Render the OpenTelemetry design sketch (screenshot_07) from names used in fs-api/day18/telemetry.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
box="border:2px solid #1f4e79;border-radius:6px;padding:8px 12px;background:#eef4fa;margin:6px"
page=f"""<html><body style='font:14px Segoe UI;margin:16px;width:1070px'>
<h3 style='margin:0 0 10px'>Day 18 design sketch: one request, one trace_id</h3>
<div style='display:flex;align-items:center'>
<div style='{box}'><b>Client</b><br>POST /ai/triage</div>&rarr;
<div style='{box};flex:1'><b>span: api.request</b> (root, parent_id=None)<br>http.route, http.request.method, http.response.status_code<br>
<div style='{box};background:#fff7d6;border-color:#b8860b;margin:8px 0 0'><b>child span: llm.call</b><br>llm.provider, llm.input_tokens, llm.output_tokens, llm.latency_ms, llm.cost_usd (only if prices are set)</div></div></div>
<div style='display:flex;margin-top:8px'>
<div style='{box};flex:1'><b>Metrics (MeterProvider)</b><br>http.requests (counter: route, status)<br>http.duration (histogram, ms)<br>llm.tokens (counter: direction, provider)<br>llm.duration (histogram, ms)</div>
<div style='{box};flex:1'><b>Structured log: events.jsonl</b><br>one JSON line per http.request / llm.call<br>fields: timestamp, event, trace_id, status, latency_ms, tokens, cost_usd, outcome<br>feeds the UTC daily report and /ops/daily</div>
<div style='{box};flex:1'><b>Exporters</b><br>traces: ConsoleSpanExporter (SDK)<br>metrics: InMemoryMetricReader<br>production: swap in an approved OTLP backend</div></div>
<p style='margin:8px 6px'><b>Never recorded:</b> prompts, replies, tokens/keys, passwords. Trace = timing tree for one request; log = discrete event joined by trace_id.</p></body></html>"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':200});pg.set_content(page);pg.screenshot(path=str(root/'screenshots'/'screenshot_07.png'),full_page=True)
