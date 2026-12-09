import pytest
import secrets
from unittest.mock import Mock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import Session
from day10.api import app
from day10.db import Base, User, get_db
from day12.security import hash_password, issue
from day14 import service, routes

@pytest.fixture
def memory_api(monkeypatch,tmp_path):
    monkeypatch.setenv('JWT_SECRET',secrets.token_urlsafe(48))
    monkeypatch.setenv('TRIAGE_LOG',str(tmp_path/'audit.jsonl'))
    monkeypatch.setenv('LLM_PROVIDER','disabled')
    monkeypatch.setenv('LLM_APPROVED','0')
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for i,role in enumerate(['employee','employee','agent'],1):
            db.add(User(id=i,name=f'Tester {i}',email=f'test{i}@example.test',role=role,password_hash=hash_password('training-password-only')))
        db.commit()
        headers={i:{'Authorization':'Bearer '+issue(db.get(User,i))} for i in (1,2,3)}
    def override():
        with Session(engine) as db: yield db
    app.dependency_overrides[get_db]=override
    try:
        with TestClient(app) as client: yield client,headers
    finally:
        app.dependency_overrides.clear();engine.dispose()

def test_tasks_crud(memory_api):
    c,h=memory_api; head=h[1]
    r=c.post('/tasks',headers=head,json={'title':'Verify VPN','due_date':'2030-01-01'});assert r.status_code==201
    ident=r.json()['id']; path=f'/tasks/{ident}'
    assert c.get(path,headers=head).json()['title']=='Verify VPN'
    assert len(c.get('/tasks',headers=head).json())==1
    assert c.put(path,headers=head,json={'title':'Replace VPN'}).json()['title']=='Replace VPN'
    assert c.patch(path,headers=head,json={'completed':True,'due_date':None}).json()['completed'] is True
    assert c.delete(path,headers=head).status_code==204
    assert c.get(path,headers=head).status_code==404
    assert c.get('/tasks',headers=head).json()==[]

def test_tasks_auth(memory_api):
    c,h=memory_api; ident=c.post('/tasks',headers=h[1],json={'title':'Private task'}).json()['id'];path=f'/tasks/{ident}'
    assert c.get(path).status_code==401
    assert c.get(path,headers=h[2]).status_code==403
    assert c.patch(path,headers=h[2],json={'completed':True}).status_code==403
    assert c.get('/tasks',headers=h[2]).json()==[]
    assert c.get(path,headers=h[3]).status_code==200
    assert c.get(path,headers=h[1]).json()['completed'] is False

@pytest.mark.parametrize('payload',[{'title':''},{'title':'x','due_date':'invalid'}])
def test_invalid_task(memory_api,payload):
    c,h=memory_api;assert c.post('/tasks',headers=h[1],json=payload).status_code==422

@pytest.mark.parametrize('bad',[{'category':'network','priority':'high','suggested_reply':' '},{'category':'network','priority':'high','suggested_reply':'x'*1001},{'category':'network','priority':'high','suggested_reply':'ok','extra':1}])
def test_triage_validation(bad,monkeypatch):
    monkeypatch.setattr(service.time,'sleep',lambda _:None)
    mock=Mock(return_value=(bad,2,3));r=service.suggest('VPN','Error',mock)
    assert r['mode']=='manual' and r['suggestion'] is None
    assert r['metrics']['attempts']==2 and r['metrics']['input_tokens']==4 and mock.call_count==2

def test_triage_mask_and_retry(monkeypatch):
    monkeypatch.setattr(service.time,'sleep',lambda _:None)
    mock=Mock(side_effect=[TimeoutError(),({'category':'network','priority':'high','suggested_reply':'Contact test@example.test'},8,4)])
    r=service.suggest('VPN','Call +91 98765 43210',mock)
    assert r['suggestion']=={'category':'network','priority':'high','suggested_reply':'Contact [EMAIL]'}
    assert r['metrics']['attempts']==2 and r['metrics']['output_tokens']==4
    assert all('[PHONE]' in x.args[1] and '98765' not in x.args[1] for x in mock.call_args_list)

def test_no_retry_on_config_error():
    mock=Mock(side_effect=RuntimeError('disabled'));r=service.suggest('VPN','Error',mock)
    assert r['mode']=='manual' and mock.call_count==1

def test_summarize_mock(memory_api,monkeypatch):
    c,h=memory_api;fake=Mock(return_value=('VPN connection needs investigation.',5,4));monkeypatch.setattr(routes,'call',fake)
    body={'text':'VPN failed. Email test@example.test'}
    assert c.post('/summarize',json=body).status_code==401
    assert c.post('/summarize',headers=h[1],json=body).status_code==403
    assert fake.call_count==0
    r=c.post('/summarize',headers=h[3],json=body);assert r.status_code==200
    assert r.json()=={'summary':'VPN connection needs investigation.'}
    assert '[EMAIL]' in fake.call_args.args[1] and 'test@example.test' not in fake.call_args.args[1]
    fake.side_effect=TimeoutError();assert c.post('/summarize',headers=h[3],json=body).status_code==503

def test_triage_api_mock(memory_api,monkeypatch):
    c,h=memory_api;fake=Mock(return_value=({'category':'network','priority':'high','suggested_reply':'Investigating VPN'},8,4));monkeypatch.setattr(service,'call',fake)
    r=c.post('/ai/triage',headers=h[3],json={'title':'VPN','description':'No connection'});assert r.status_code==200 and r.json()['suggestion']['category']=='network'
    assert fake.call_count==1
