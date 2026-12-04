"""Record ACTUAL status codes per endpoint/actor on a throwaway temp SQLite DB (no asserts, observed values)."""
import os, secrets, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fs-api'))
os.environ['JWT_SECRET'] = secrets.token_urlsafe(48)
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from day10.api import app
from day10.db import Base, User, Task, Ticket, get_db, make_engine
from day12.security import hash_password
tmp = tempfile.mkdtemp(); engine = make_engine('sqlite:///' + tmp + '/m.db'); Base.metadata.create_all(engine)
pw = secrets.token_urlsafe(20)
def seed():
    with Session(engine) as db:
        for i, role in enumerate(['employee', 'employee', 'agent'], 1):
            if not db.get(User, i): db.add(User(id=i, name=f'User {i}', email=f'user{i}@example.test', role=role, password_hash=hash_password(pw)))
        db.flush()
        for i in (1, 2):
            if not db.get(Task, i): db.add(Task(id=i, title=f'T{i}', owner_id=i))
            if not db.get(Ticket, i): db.add(Ticket(id=i, title=f'K{i}', description='x', priority='high', user_id=i))
        db.commit()
def override():
    with Session(engine) as db: yield db
app.dependency_overrides[get_db] = override
rows = [
 ('GET /me', 'GET', '/me', None, '/me'), ('GET /tasks', 'GET', '/tasks', None, '/tasks'),
 ('POST /tasks', 'POST', '/tasks', {'title': 'n'}, '/tasks'),
 ('GET /tasks/{id}', 'GET', '/tasks/{o}', None, ''), ('PUT /tasks/{id}', 'PUT', '/tasks/{o}', {'title': 'u'}, ''),
 ('PATCH /tasks/{id}', 'PATCH', '/tasks/{o}', {'completed': True}, ''), ('DELETE /tasks/{id}', 'DELETE', '/tasks/{o}', None, ''),
 ('GET /users', 'GET', '/users', None, ''), ('POST /users', 'POST', '/users', {'name': 'N', 'email': 'n{r}@example.test', 'password': 'Training-pass-2026'}, ''),
 ('GET /tickets', 'GET', '/tickets', None, ''), ('POST /tickets', 'POST', '/tickets', {'title': 'n', 'description': 'd', 'priority': 'low', 'user_id': '{o}'}, ''),
 ('GET /tickets/{id}', 'GET', '/tickets/{o}', None, ''), ('PATCH /tickets/{id} (title)', 'PATCH', '/tickets/{o}', {'title': 'x'}, ''),
 ('PATCH /tickets/{id} (status)', 'PATCH', '/tickets/{o}', {'status': 'in_progress'}, ''), ('DELETE /tickets/{id}', 'DELETE', '/tickets/{o}', None, ''),
 ('GET /tickets/{id}/comments', 'GET', '/tickets/{o}/comments', None, ''),
 ('POST comment (own user_id)', 'POST', '/tickets/{o}/comments', {'body': 'c', 'user_id': '{me}'}, ''),
 ('POST comment (spoofed author)', 'POST', '/tickets/{o}/comments', {'body': 'c', 'user_id': '{sp}'}, ''),
]
import json
with TestClient(app) as c:
    seed()
    tok = {i: {'Authorization': 'Bearer ' + c.post('/token', data={'username': f'user{i}@example.test', 'password': pw}).json()['access_token']} for i in (1, 2, 3)}
    print(f"{'Endpoint':34}{'No token':>9}{'Emp own':>9}{'Emp other':>10}{'Agent':>7}")
    n = [0]
    def call(m, p, b, actor, target):
        seed(); n[0] += 1
        path = p.replace('{o}', str(target))
        body = json.loads(json.dumps(b).replace('"{o}"', str(target)).replace('"{me}"', str(actor or 0)).replace('"{sp}"', str(1 if actor == 3 else 3)).replace('{r}', str(n[0]))) if b else None
        h = tok[actor] if actor else {}
        return c.request(m, path, headers=h, **({'json': body} if body else {})).status_code
    for label, m, p, b, _ in rows:
        res = [call(m, p, b, None, 1), call(m, p, b, 1, 1), call(m, p, b, 1, 2), call(m, p, b, 3, 2)]
        print(f'{label:34}{res[0]:>9}{res[1]:>9}{res[2]:>10}{res[3]:>7}')
    print('\nPublic: POST /register (role:"agent" in body) ->', c.post('/register', json={'name': 'R', 'email': 'r@example.test', 'password': pw, 'role': 'agent'}).json().get('role'))
    print('Public: POST /token wrong password ->', c.post('/token', data={'username': 'user1@example.test', 'password': 'wrong-pass'}).status_code)
    print("Public: POST /token SQLi-style username ->", c.post('/token', data={'username': "' OR 1=1 --", 'password': 'x'}).status_code)
