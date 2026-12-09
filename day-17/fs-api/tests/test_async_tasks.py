import pytest

def test_async_task_crud(monkeypatch,tmp_path):
    pytest.importorskip('aiosqlite')
    from fastapi.testclient import TestClient
    monkeypatch.setenv('ASYNC_DATABASE_URL','sqlite+aiosqlite:///'+str(tmp_path/'async.db'))
    monkeypatch.setenv('JWT_SECRET','test-only-secret-at-least-32-characters')
    from async_tasks.main import app
    with TestClient(app) as c:
        for i in (1,2):assert c.post('/register',json={'name':f'User {i}','email':f'u{i}@example.test','password':'test-password-only'}).status_code==201
        def headers(i):
            r=c.post('/token',data={'username':f'u{i}@example.test','password':'test-password-only'});assert r.status_code==200;return {'Authorization':'Bearer '+r.json()['access_token']}
        h=headers(1);other=headers(2);r=c.post('/tasks',headers=h,json={'title':'VPN'});assert r.status_code==201;path='/tasks/'+str(r.json()['id'])
        assert c.get(path).status_code==401;assert c.get(path,headers=other).status_code==403
        assert c.put(path,headers=h,json={'title':'VPN updated'}).status_code==200
        assert c.patch(path,headers=h,json={'completed':True}).json()['completed'] is True
        assert c.delete(path,headers=h).status_code==204;assert c.get(path,headers=h).status_code==404
