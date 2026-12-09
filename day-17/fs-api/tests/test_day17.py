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


def test_embedding_cache_only_embeds_new_documents(monkeypatch):
    pytest = __import__('pytest'); pytest.importorskip('chromadb')
    from types import SimpleNamespace
    from day17 import search as S
    monkeypatch.setenv('EMBEDDING_MODE', 'fixture'); S.DOC_CACHE.clear()
    calls = []
    class Counting(S.Embeddings):
        def __call__(self, texts): calls.append(len(texts)); return super().__call__(texts)
    emb = Counting()
    rows = [SimpleNamespace(id=1, title='VPN', description='drops'), SimpleNamespace(id=2, title='printer', description='jam')]
    S.ChromaIndex().rank(rows, 'VPN', emb); S.ChromaIndex().rank(rows, 'printer', emb)
    assert calls == [3, 1]                      # second request embeds only the new query
    rows[0].description = 'changed text'        # content change -> new fingerprint -> re-embedded
    S.ChromaIndex().rank(rows, 'VPN', emb)
    assert calls == [3, 1, 2]


def test_scores_sorted_descending_and_top_three(monkeypatch):
    from types import SimpleNamespace
    from day17 import search as S
    monkeypatch.setenv('EMBEDDING_MODE', 'fixture'); S.DOC_CACHE.clear()
    rows = [SimpleNamespace(id=i, title=t, description=d) for i, (t, d) in enumerate([('VPN', 'tunnel drops'), ('printer', 'paper jam'), ('VPN client', 'vpn drops often'), ('battery', 'drains'), ('wifi', 'wireless')], 1)]
    out = S.ChromaIndex().rank(rows, 'vpn drops', S.Embeddings())
    scores = [s for _, s in out]
    assert len(out) == 3 and scores == sorted(scores, reverse=True) and all(-1 <= s <= 1 for s in scores)


def test_provider_disabled_raises_and_endpoint_503(monkeypatch):
    from day17.search import Embeddings
    import pytest
    monkeypatch.setenv('EMBEDDING_MODE', 'disabled')
    with pytest.raises(RuntimeError): Embeddings()(['x'])
    monkeypatch.setenv('EMBEDDING_MODE', 'openai'); monkeypatch.setenv('LLM_APPROVED', '0')
    with pytest.raises(RuntimeError): Embeddings()(['x'])


def test_agent_sees_all_resolved_employee_sees_own_and_missing_record_404(monkeypatch):
    from fastapi.testclient import TestClient
    from sqlalchemy.pool import StaticPool
    from day10.api import app
    from day10.db import get_db
    from day12.security import issue
    from day17 import routes
    monkeypatch.setenv('JWT_SECRET', 'test-only-secret-at-least-32-characters')
    e = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool); Base.metadata.create_all(e)
    with Session(e) as db:
        db.add_all([User(id=1, name='A', email='a@example.test', role='employee', password_hash='x'), User(id=2, name='B', email='b@example.test', role='employee', password_hash='x'), User(id=3, name='G', email='g@example.test', role='agent', password_hash='x')]); db.flush()
        db.add_all([Ticket(id=1, title='VPN A', description='a', priority='low', status='resolved', user_id=1), Ticket(id=2, title='VPN B', description='b', priority='low', status='resolved', user_id=2), Ticket(id=3, title='VPN open', description='c', priority='low', status='open', user_id=1)]); db.commit()
        ha = {'Authorization': 'Bearer ' + issue(db.get(User, 1))}; hg = {'Authorization': 'Bearer ' + issue(db.get(User, 3))}
    def override():
        with Session(e) as db: yield db
    class Idx:
        def rank(self, rows, query, embed): return [(r.id, .9 - .1 * n) for n, r in enumerate(rows)]
    real = routes.search
    monkeypatch.setattr(routes, 'search', lambda db, u, q, x=None: real(db, u, q, x, index=Idx()))
    app.dependency_overrides[get_db] = override
    try:
        with TestClient(app) as c:
            emp = c.post('/knowledge/similar', headers=ha, json={'query': 'VPN'}).json()['items']
            ag = c.post('/knowledge/similar', headers=hg, json={'query': 'VPN'}).json()['items']
            assert [i['id'] for i in emp] == [1]                       # own resolved only; open ticket 3 and B's ticket 2 excluded
            assert sorted(i['id'] for i in ag) == [1, 2]               # agent: all resolved, still no open ticket
            assert [i['id'] for i in c.post('/knowledge/similar', headers=hg, json={'query': 'VPN', 'exclude_ticket_id': 1}).json()['items']] == [2]
            assert c.post('/knowledge/similar', headers=ha, json={'query': 'VPN', 'exclude_ticket_id': 999}).status_code == 404
            assert c.post('/knowledge/similar', headers=ha, json={'query': '   '}).status_code == 422
    finally: app.dependency_overrides.clear(); e.dispose()
