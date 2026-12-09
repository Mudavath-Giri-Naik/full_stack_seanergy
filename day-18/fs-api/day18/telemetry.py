import json,logging,os,time,threading
from datetime import datetime,timezone
from pathlib import Path
from opentelemetry import trace,metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor,ConsoleSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.trace import Status,StatusCode
resource=Resource.create({'service.name':'employee-support'})
provider=TracerProvider(resource=resource)
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
reader=InMemoryMetricReader();meter_provider=MeterProvider(resource=resource,metric_readers=[reader]);metrics.set_meter_provider(meter_provider)
tracer=trace.get_tracer('day18');meter=metrics.get_meter('day18')
requests=meter.create_counter('http.requests');latency=meter.create_histogram('http.duration',unit='ms');tokens=meter.create_counter('llm.tokens');llm_duration=meter.create_histogram('llm.duration',unit='ms')
lock=threading.Lock();log=logging.getLogger('day18')
def record(event,**fields):
    ctx=trace.get_current_span().get_span_context()
    row={'timestamp':datetime.now(timezone.utc).isoformat(),'event':event,'trace_id':format(ctx.trace_id,'032x') if ctx.is_valid else None,**fields}
    line=json.dumps(row,separators=(',',':'));path=Path(os.getenv('TELEMETRY_FILE','telemetry/events.jsonl'))
    with lock:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('a',encoding='utf-8') as f:f.write(line+'\n')
    log.info(line)
def instrument_call(original):
    def wrapped(*args,**kwargs):
        start=time.perf_counter();kind=os.getenv('LLM_PROVIDER','disabled')
        with tracer.start_as_current_span('llm.call') as span:
            span.set_attribute('llm.provider',kind)
            try:
                result,ti,to=original(*args,**kwargs)
                elapsed=round((time.perf_counter()-start)*1000,2)
                span.set_attribute('llm.input_tokens',ti);span.set_attribute('llm.output_tokens',to);span.set_attribute('llm.latency_ms',elapsed)
                tokens.add(ti,{'direction':'input','provider':kind});tokens.add(to,{'direction':'output','provider':kind});llm_duration.record(elapsed,{'provider':kind})
                # Prices must be supplied for the actual provider/model. No invented costs.
                a=os.getenv('LLM_INPUT_USD_PER_MILLION');b=os.getenv('LLM_OUTPUT_USD_PER_MILLION')
                cost=(ti*float(a)+to*float(b))/1e6 if a and b else None
                if cost is not None:span.set_attribute('llm.cost_usd',cost)
                record('llm.call',provider=kind,latency_ms=elapsed,input_tokens=ti,output_tokens=to,cost_usd=cost,outcome='ok')
                return result,ti,to
            except Exception as e:
                span.set_status(Status(StatusCode.ERROR));elapsed=round((time.perf_counter()-start)*1000,2);span.set_attribute('llm.latency_ms',elapsed)
                llm_duration.record(elapsed,{'provider':kind});record('llm.call',provider=kind,latency_ms=elapsed,input_tokens=None,output_tokens=None,cost_usd=None,outcome='error',error_type=type(e).__name__)
                raise
    return wrapped

def report(path=None):
    from collections import defaultdict
    from math import ceil
    path=Path(path or os.getenv('TELEMETRY_FILE','telemetry/events.jsonl'))
    groups=defaultdict(lambda:{'requests':0,'errors':0,'latencies':[],'llm_calls':0,'llm_errors':0,'input_tokens':0,'output_tokens':0,'known_cost_usd':0.0,'unknown_cost_calls':0})
    for line in path.read_text(encoding='utf-8').splitlines() if path.exists() else []:
        try:r=json.loads(line)
        except ValueError:continue
        g=groups[r['timestamp'][:10]]
        if r['event']=='http.request':
            g['requests']+=1;g['errors']+=int(r['status']>=400);g['latencies'].append(r['latency_ms'])
        elif r['event']=='llm.call':
            g['llm_calls']+=1;g['llm_errors']+=int(r['outcome']=='error');g['input_tokens']+=r.get('input_tokens') or 0;g['output_tokens']+=r.get('output_tokens') or 0
            if r.get('cost_usd') is None:g['unknown_cost_calls']+=1
            else:g['known_cost_usd']+=r['cost_usd']
    out=[]
    for day,g in sorted(groups.items()):
        vals=sorted(g.pop('latencies'));g['p95_ms']=vals[ceil(.95*len(vals))-1] if vals else None;g['known_cost_usd']=round(g['known_cost_usd'],8);out.append({'day_utc':day,**g})
    return out
