from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from day10.db import Base,User,Ticket
from day17.search import search,Embeddings
class Index:
    def rank(self,rows,query,embed):return [(r.id,.8) for r in rows]
def test_scope_resolved_only():
    e=create_engine('sqlite://');Base.metadata.create_all(e)
    with Session(e) as db:
        u=User(name='A',email='a@example.test',role='employee');v=User(name='B',email='b@example.test',role='agent');db.add_all([u,v]);db.flush()
        for owner,status in [(u,'resolved'),(v,'resolved'),(u,'open')]:db.add(Ticket(title='VPN',description='fixed',priority='low',status=status,user_id=owner.id))
        db.commit();assert len(search(db,u,'VPN',index=Index()))==1;assert len(search(db,v,'VPN',index=Index()))==2;assert search(db,u,'VPN',exclude=1,index=Index())==[]
def test_fixture_vectors(monkeypatch):
    monkeypatch.setenv('EMBEDDING_MODE','fixture');e=Embeddings();assert e(['VPN'])[0]==e(['VPN'])[0];assert len(e(['VPN'])[0])==256

def test_chroma(monkeypatch):
    import pytest
    pytest.importorskip('chromadb')
    from day17.search import ChromaIndex
    from types import SimpleNamespace
    monkeypatch.setenv('EMBEDDING_MODE','fixture')
    rows=[SimpleNamespace(id=1,title='VPN',description='network'),SimpleNamespace(id=2,title='printer',description='jam')]
    assert ChromaIndex().rank(rows,'VPN network',Embeddings())[0][0]==1


def test_search_endpoint(monkeypatch,tmp_path):
    from fastapi.testclient import TestClient
    from sqlalchemy.pool import StaticPool
    from day10.api import app
    from day10.db import get_db
    from day12.security import issue
    from day17 import routes
    monkeypatch.setenv('JWT_SECRET','test-only-secret-at-least-32-characters')
    e=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(e)
    with Session(e) as db:
        db.add_all([User(id=1,name='A',email='a@example.test',role='employee',password_hash='present'),User(id=2,name='B',email='b@example.test',role='employee',password_hash='present')]);db.flush();db.add(Ticket(id=1,title='VPN',description='fixed',priority='low',status='resolved',user_id=2));db.commit();h={'Authorization':'Bearer '+issue(db.get(User,1))}
    def override():
        with Session(e) as db:yield db
    app.dependency_overrides[get_db]=override
    try:
        with TestClient(app) as c:
            assert c.post('/knowledge/similar',json={'query':'VPN'}).status_code==401
            assert c.post('/knowledge/similar',headers=h,json={'query':'VPN','exclude_ticket_id':1}).status_code==403
            assert c.post('/knowledge/similar',headers=h,json={'query':'VPN'}).json()=={'items':[]}
            def unavailable(*a,**kw):raise RuntimeError('disabled')
            monkeypatch.setattr(routes,'search',unavailable)
            assert c.post('/knowledge/similar',headers=h,json={'query':'VPN'}).status_code==503
    finally:app.dependency_overrides.clear();e.dispose()
