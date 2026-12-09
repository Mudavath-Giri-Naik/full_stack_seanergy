"""TEST TELEMETRY ONLY: injected provider response, not a live model call. Prices are test values."""
import os,sys,json,tempfile
sys.path.insert(0,'fs-api')
tmp=tempfile.mkdtemp();os.environ.update(TELEMETRY_FILE=tmp+'/events.jsonl',LLM_PROVIDER='injected-test',LLM_INPUT_USD_PER_MILLION='2',LLM_OUTPUT_USD_PER_MILLION='4')
from day18.telemetry import tracer,instrument_call,report,record
print('=== TEST TELEMETRY (injected response, test prices) ===',flush=True)
with tracer.start_as_current_span('api.request') as s:
    instrument_call(lambda:('injected reply',120,45))()
    s.set_attribute('http.route','/ai/triage');s.set_attribute('http.response.status_code',200)
with tracer.start_as_current_span('api.request'):
    def bad():raise TimeoutError()
    try:instrument_call(bad)()
    except TimeoutError:record('http.request',route='/ai/triage',method='POST',status=502,latency_ms=12.0)
print('=== TEST DAILY REPORT ===');print(json.dumps(report(),indent=2))
print('=== TEST JSONL EVENTS ===');print(open(os.environ['TELEMETRY_FILE']).read())
