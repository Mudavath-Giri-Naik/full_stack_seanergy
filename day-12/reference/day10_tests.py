import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import inspect,select
from alembic.config import Config
from alembic import command
from day10.api import app
from day10.db import make_engine,get_db,Ticket,User
from day10.memory import app as memory
@pytest.fixture
def client(tmp_path,monkeypatch):
    url=f'sqlite:///{tmp_path}/test.db'; monkeypatch.setenv('DATABASE_URL',url)
    command.upgrade(Config('alembic.ini'),'head'); engine=make_engine(url)
    def override():
        with Session(engine) as s: yield s
    app.dependency_overrides[get_db]=override
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear(); engine.dispose()
def user(c,email='dev@example.test'):
    r=c.post('/users',json={'name':'Dev User','email':email}); assert r.status_code==201; return r.json()['id']
def ticket(c,uid,priority='high'):
    r=c.post('/tickets',json={'title':'VPN issue','description':'Connection lost','priority':priority,'user_id':uid}); assert r.status_code==201; return r.json()['id']
def test_memory_crud():
    c=TestClient(memory); r=c.post('/tasks',json={'title':'Review API'}); i=r.json()['id']; assert r.status_code==201
    assert c.get('/tasks').status_code==200; assert c.get(f'/tasks/{i}').status_code==200
    assert c.put(f'/tasks/{i}',json={'title':'Review API','completed':True}).json()['completed']
    assert c.delete(f'/tasks/{i}').status_code==204; assert c.get(f'/tasks/{i}').status_code==404
    assert c.post('/tasks',json={'title':''}).status_code==422
def test_task_create_read(client):
    r=client.post('/tasks',json={'title':'Review migration','due_date':'2026-12-03'}); assert r.status_code==201; i=r.json()['id']; assert client.get(f'/tasks/{i}').json()==r.json(); assert len(client.get('/tasks').json())==1
def test_task_put(client):
    i=client.post('/tasks',json={'title':'Old','completed':True,'due_date':'2026-12-03'}).json()['id']; r=client.put(f'/tasks/{i}',json={'title':'New'}); assert r.json()['completed'] is False and r.json()['due_date'] is None
def test_task_patch(client):
    i=client.post('/tasks',json={'title':'Old'}).json()['id']; r=client.patch(f'/tasks/{i}',json={'completed':True}); assert r.json()['title']=='Old' and r.json()['completed'] is True
def test_task_delete(client):
    i=client.post('/tasks',json={'title':'Old'}).json()['id']; r=client.delete(f'/tasks/{i}'); assert r.status_code==204 and not r.content; assert client.get(f'/tasks/{i}').status_code==404
@pytest.mark.parametrize('path,payload,expected', [('/tasks',{'title':''},422),('/tasks',{'title':'X','due_date':'bad'},422),('/tickets',{'title':'X','description':'Y','priority':'urgent','user_id':1},422),('/tickets',{'title':'X','description':'Y','priority':'low','user_id':999},404)])
def test_errors(client,path,payload,expected):
    r=client.post(path,json=payload); assert r.status_code==expected; assert r.headers['content-type']=='application/problem+json'; assert {'type','title','status','detail','code'} <= r.json().keys(); assert 'Traceback' not in r.text
def test_missing_task(client):
    r=client.get('/tasks/999'); assert r.status_code==404 and r.json()['code']=='task_not_found'
def test_duplicate_email(client):
    user(client); assert client.post('/users',json={'name':'Other','email':'dev@example.test'}).status_code==409
def test_ticket_read_update(client):
    i=ticket(client,user(client)); assert client.get(f'/tickets/{i}').json()['status']=='open'; assert client.patch(f'/tickets/{i}',json={'status':'in_progress'}).json()['status']=='in_progress'
def test_filter_pagination(client):
    u=user(client); ticket(client,u); ticket(client,u,'low'); i=ticket(client,u); client.patch(f'/tickets/{i}',json={'status':'resolved'}); r=client.get('/tickets?status=open&priority=high&offset=0&limit=1').json(); assert r['total']==1 and len(r['items'])==1; assert client.get('/tickets?offset=1&limit=1').json()['items'][0]['id']==2
def test_bad_pagination(client): assert client.get('/tickets?limit=0').status_code==422
def test_comments(client):
    u=user(client); i=ticket(client,u); r=client.post(f'/tickets/{i}/comments',json={'user_id':u,'body':'Investigating'}); assert r.status_code==201; assert client.get(f'/tickets/{i}/comments').json()==[r.json()]; assert client.delete(f'/tickets/{i}').status_code==204
    assert client.get(f'/tickets/{i}/comments').status_code==404
def test_injection(client):
    u=user(client); r=client.post('/tickets',json={'title':"'; DROP TABLE tickets; --",'description':'literal text','priority':'low','user_id':u}); assert r.status_code==201; assert client.get('/tickets').json()['total']==1; assert client.get('/tickets?status=open%27%20OR%201=1').status_code==422
def test_null_patch(client):
    i=ticket(client,user(client)); assert client.patch(f'/tickets/{i}',json={'title':None}).status_code==422
def test_openapi(client):
    r=client.get('/openapi.json'); assert r.status_code==200; assert '/tickets/{id}/comments' in r.json()['paths']; assert client.get('/docs').status_code==200
def test_migrations_join(tmp_path,monkeypatch):
    url=f'sqlite:///{tmp_path}/empty.db'; monkeypatch.setenv('DATABASE_URL',url); command.upgrade(Config('alembic.ini'),'head'); engine=make_engine(url); assert 'due_date' in {c['name'] for c in inspect(engine).get_columns('tasks')}
    with Session(engine) as s:
        u=User(name='Dev',email='dev@example.test'); s.add(u); s.flush(); s.add(Ticket(title='Laptop',description='Issue',priority='high',user_id=u.id)); s.commit(); assert s.execute(select(Ticket.title,User.name).join(Ticket.user)).one()==('Laptop','Dev')
    engine.dispose()
