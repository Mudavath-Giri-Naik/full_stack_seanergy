import secrets
import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from day10.api import app
from day10.db import Base, User, Task, Ticket, get_db, make_engine
from day12.security import hash_password, issue, secret

@pytest.fixture
def scenario(tmp_path):
    import os
    os.environ['JWT_SECRET']=secrets.token_urlsafe(48)
    engine=make_engine('sqlite:///'+str(tmp_path/'test.db'))
    Base.metadata.create_all(engine)
    password=secrets.token_urlsafe(20)
    with Session(engine) as db:
        for i,role in enumerate(['employee','employee','agent'],1):
            db.add(User(id=i,name=f'User {i}',email=f'user{i}@example.test',role=role,password_hash=hash_password(password)))
        db.flush()
        for i in [1,2]:
            db.add(Task(id=i,title=f'Task {i}',owner_id=i))
            db.add(Ticket(id=i,title=f'Ticket {i}',description='Issue',priority='high',user_id=i))
        db.commit()
    def override():
        with Session(engine) as db: yield db
    app.dependency_overrides[get_db]=override
    with TestClient(app) as c:
        headers={i:{'Authorization':'Bearer '+c.post('/token',data={'username':f'user{i}@example.test','password':password}).json()['access_token']} for i in [1,2,3]}
        yield c,headers,engine,password
    app.dependency_overrides.clear();engine.dispose()

# Each protected endpoint is checked anonymously, as employee, and as agent.
@pytest.mark.parametrize('method,path,body,employee,agent_status',[
 ('GET','/me',None,200,200),('GET','/tasks',None,200,200),
 ('GET','/tasks/2',None,403,200),('POST','/tasks',{'title':'New task'},201,201),
 ('PUT','/tasks/2',{'title':'Updated'},403,200),('PATCH','/tasks/2',{'completed':True},403,200),
 ('GET','/users',None,200,200),('POST','/users',{'name':'New','email':'new@example.test','password':'Training-pass-2026'},403,201),
 ('GET','/tickets',None,200,200),('GET','/tickets/2',None,403,200),
 ('POST','/tickets',{'title':'New','description':'Issue','priority':'low','user_id':2},403,201),
 ('PATCH','/tickets/2',{'status':'resolved'},403,200),('GET','/tickets/2/comments',None,403,200),
 ('POST','/tickets/2/comments',{'body':'Checking','user_id':3},403,201),
 ('DELETE','/tasks/2',None,403,204),('DELETE','/tickets/2',None,403,204),
])
def test_endpoint_matrix(scenario,method,path,body,employee,agent_status):
    c,h,_,_=scenario
    kwargs={'json':body} if body is not None else {}
    assert c.request(method,path,**kwargs).status_code==401
    assert c.request(method,path,headers=h[1],**kwargs).status_code==employee
    assert c.request(method,path,headers=h[3],**kwargs).status_code==agent_status

def test_owner_workflow(scenario):
    c,h,_,_=scenario
    assert c.get('/tasks/1',headers=h[1]).status_code==200
    assert c.put('/tasks/1',headers=h[1],json={'title':'My task'}).status_code==200
    assert c.patch('/tasks/1',headers=h[1],json={'completed':True}).status_code==200
    assert c.get('/tickets/1',headers=h[1]).status_code==200
    assert c.patch('/tickets/1',headers=h[1],json={'title':'My ticket'}).status_code==200
    assert c.patch('/tickets/1',headers=h[1],json={'status':'closed'}).status_code==403
    assert c.post('/tickets/1/comments',headers=h[1],json={'body':'My update','user_id':1}).status_code==201
    assert c.post('/tickets/1/comments',headers=h[1],json={'body':'Impersonation','user_id':3}).status_code==403
    assert c.get('/tickets/1/comments',headers=h[1]).status_code==200
    for endpoint in ['/tasks','/tickets']:
        data=c.get(endpoint,headers=h[1]).json(); rows=data if isinstance(data,list) else data['items']
        assert all(r['id']!=2 for r in rows)
    assert [u['id'] for u in c.get('/users',headers=h[1]).json()]==[1]
    t=c.post('/tickets',headers=h[1],json={'title':'Own','description':'Own','priority':'low','user_id':1}).json()
    assert c.delete(f"/tickets/{t['id']}",headers=h[1]).status_code==204
    assert c.delete('/tasks/1',headers=h[1]).status_code==204

def test_credentials_and_registration(scenario):
    c,h,engine,password=scenario
    r=c.post('/register',json={'name':'New employee','email':'registered@example.test','password':password,'role':'agent'})
    assert r.status_code==201 and r.json()['role']=='employee' and 'password_hash' not in r.json()
    with Session(engine) as db:
        stored=db.get(User,r.json()['id']).password_hash
        assert stored.startswith('$argon2id$') and stored!=password
    assert c.post('/token',data={'username':'user1@example.test','password':'wrong'}).status_code==401
    assert c.post('/token',data={'username':"' OR 1=1 --",'password':password}).status_code==401
    token=h[1]['Authorization'].split()[1]
    claims=jwt.decode(token,secret(),algorithms=['HS256'],audience='ticket-api',issuer='employee-support')
    assert claims['sub']=='1' and claims['exp']>claims['iat']
    claims['exp']=1
    expired=jwt.encode(claims,secret(),algorithm='HS256')
    for bad in [expired,token[:-10]+'invalid']:
        assert c.get('/me',headers={'Authorization':'Bearer '+bad}).status_code==401
