import pytest
import httpx
from openai import RateLimitError
from day14.service import suggest, mask, Triage
from test_day12 import scenario
from day14 import routes

def test_mask():
    assert mask('Contact abc@example.test or +91 98765 43210')=='Contact [EMAIL] or [PHONE]'
def test_retry_and_validation():
    seen=[]
    def fake(system,text,schema):
        seen.append(text)
        return ({'category':'wrong'} if len(seen)==1 else {'category':'network','priority':'high','suggested_reply':'Checking connection.'},10,5)
    r=suggest('VPN','Blocked abc@example.test',fake)
    assert r['mode']=='suggestion' and r['metrics']['attempts']==2 and r['metrics']['input_tokens']==20
    assert all('abc@example.test' not in t for t in seen)
def test_timeout_fallback():
    def fail(*args): raise TimeoutError()
    r=suggest('VPN','Blocked',fail)
    assert r['mode']=='manual' and r['suggestion'] is None and r['metrics']['attempts']==2

def test_rate_limit_retries_once():
    response = httpx.Response(429, request=httpx.Request('POST', 'https://provider.example.test'))

    def fail(*args):
        raise RateLimitError('Controlled rate limit', response=response, body=None)

    result = suggest('VPN', 'Blocked', fail)
    assert result['mode'] == 'manual'
    assert result['metrics']['attempts'] == 2
@pytest.mark.parametrize('bad',[{'category':'bad','priority':'high','suggested_reply':'ok'},{'category':'network','priority':'urgent','suggested_reply':'ok'},{'category':'network','priority':'high','suggested_reply':''}])
def test_bad_schema(bad):
    assert suggest('VPN','Issue',lambda *a:(bad,1,1))['mode']=='manual'
def test_routes(scenario,monkeypatch,tmp_path):
    c,h,_,_=scenario; monkeypatch.setenv('TRIAGE_LOG',str(tmp_path/'log.jsonl'))
    monkeypatch.setenv('LLM_PROVIDER','disabled')
    body={'title':'VPN','description':'Connection blocked'}
    assert c.post('/ai/triage',json=body).status_code==401
    assert c.post('/ai/triage',headers=h[1],json=body).status_code==403
    r=c.post('/ai/triage',headers=h[3],json=body).json();assert r['mode']=='manual'
    assert c.post('/ai/decision',headers=h[3],json={'suggestion_id':r['suggestion_id'],'action':'manual','final':{'category':'network','priority':'high','suggested_reply':'Check VPN'}}).status_code==200
    assert 'Check VPN' not in (tmp_path/'log.jsonl').read_text()
    assert 'manual support' in c.post('/chat',headers=h[3],json={'message':'Help'}).text
    assert c.post('/tickets',headers=h[3],json={**body,'priority':'high','category':'network','user_id':1}).json()['category']=='network'
