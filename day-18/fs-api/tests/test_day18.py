import json
from day18.telemetry import instrument_call, report, tracer
import pytest

def test_trace_usage_and_daily_cost(monkeypatch,tmp_path):
    path=tmp_path/'events.jsonl';monkeypatch.setenv('TELEMETRY_FILE',str(path));monkeypatch.setenv('LLM_INPUT_USD_PER_MILLION','2');monkeypatch.setenv('LLM_OUTPUT_USD_PER_MILLION','4')
    with tracer.start_as_current_span('api.request') as span:
        assert instrument_call(lambda:('ok',100,50))()==('ok',100,50)
        expected=format(span.get_span_context().trace_id,'032x')
    row=json.loads(path.read_text());assert row['trace_id']==expected;assert row['input_tokens']==100;assert report(path)[0]['known_cost_usd']==.0004

def test_unknown_cost_and_error(monkeypatch,tmp_path):
    path=tmp_path/'events.jsonl';monkeypatch.setenv('TELEMETRY_FILE',str(path));monkeypatch.delenv('LLM_INPUT_USD_PER_MILLION',raising=False);monkeypatch.delenv('LLM_OUTPUT_USD_PER_MILLION',raising=False)
    instrument_call(lambda:('ok',5,2))()
    def bad():raise TimeoutError()
    with pytest.raises(TimeoutError):instrument_call(bad)()
    r=report(path)[0];assert r['unknown_cost_calls']==2 and r['llm_errors']==1
