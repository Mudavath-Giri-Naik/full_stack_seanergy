import os,time,logging
from contextlib import asynccontextmanager
from fastapi import Request,HTTPException
from sqlalchemy import text
from opentelemetry.trace import Status,StatusCode
from day18 import telemetry as t
from day10.api import app
from day10.db import engine
from day12.security import Current,agent,secret
from day14 import service,routes
logging.basicConfig(level=logging.INFO)
# Instrument the actual model boundary used by triage and summarization.
service.call=t.instrument_call(service.call);routes.call=service.call
@asynccontextmanager
async def lifespan(app):
    secret()
    if not os.getenv('DATABASE_URL'):raise RuntimeError('DATABASE_URL is required')
    if os.getenv('LLM_APPROVED')=='1':
        kind=os.getenv('LLM_PROVIDER')
        keys={'openai':('OPENAI_API_KEY','OPENAI_MODEL'),'anthropic':('ANTHROPIC_API_KEY','ANTHROPIC_MODEL')}
        if kind not in keys or any(not os.getenv(k) for k in keys[kind]):raise RuntimeError('Provider configuration missing')
        for key in ('LLM_INPUT_USD_PER_MILLION','LLM_OUTPUT_USD_PER_MILLION'):
            if os.getenv(key) and float(os.environ[key])<0:raise RuntimeError('Invalid price')
    with engine.connect() as c:c.execute(text('SELECT 1'))
    yield
app.router.lifespan_context=lifespan
@app.middleware('http')
async def observe(request:Request,call_next):
    start=time.perf_counter();status=500
    with t.tracer.start_as_current_span('api.request') as span:
        try:
            response=await call_next(request);status=response.status_code;return response
        finally:
            route=getattr(request.scope.get('route'),'path','unmatched');elapsed=round((time.perf_counter()-start)*1000,2)
            span.set_attribute('http.route',route);span.set_attribute('http.request.method',request.method);span.set_attribute('http.response.status_code',status)
            if status>=500:span.set_status(Status(StatusCode.ERROR))
            t.requests.add(1,{'route':route,'status':status});t.latency.record(elapsed,{'route':route});t.record('http.request',route=route,method=request.method,status=status,latency_ms=elapsed)
@app.get('/health')
def health():
    try:
        with engine.connect() as c:c.execute(text('SELECT 1'))
        return {'status':'ok','database':'reachable'}
    except Exception:raise HTTPException(503,'Database unavailable')
@app.get('/ops/daily')
def daily(user:Current):
    agent(user);return {'days':t.report(),'cost_note':'Known costs only; unknown_cost_calls must be reviewed. Streaming chat and embeddings are outside this triage/summarize cost scope.'}
