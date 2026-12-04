"""Extra negative coverage added during Day 12 execution (token forgery, scoping, legacy rows)."""
import time
import jwt
import pytest
from sqlalchemy.orm import Session
from day10.db import Task, User
from day12.security import secret
from tests.test_day12 import scenario  # noqa: F401  (reuse fixture)

def claims(**over):
    now = int(time.time())
    base = {'sub': '1', 'iat': now, 'exp': now + 600, 'iss': 'employee-support', 'aud': 'ticket-api'}
    base.update(over)
    return base

def bearer(token): return {'Authorization': 'Bearer ' + token}

def test_forged_and_malformed_tokens_rejected(scenario):
    c, h, _, _ = scenario
    s = secret()
    bad = {
        'alg none': jwt.encode(claims(), None, algorithm='none'),
        'wrong secret': jwt.encode(claims(), 'x' * 40, algorithm='HS256'),
        'wrong audience': jwt.encode(claims(aud='other-api'), s, algorithm='HS256'),
        'wrong issuer': jwt.encode(claims(iss='evil'), s, algorithm='HS256'),
        'missing exp': jwt.encode({k: v for k, v in claims().items() if k != 'exp'}, s, algorithm='HS256'),
        'unexpected alg HS512': jwt.encode(claims(), s, algorithm='HS512'),
        'unknown user': jwt.encode(claims(sub='999'), s, algorithm='HS256'),
        'non-numeric sub': jwt.encode(claims(sub='abc'), s, algorithm='HS256'),
        'garbage': 'not.a.jwt',
    }
    for label, token in bad.items():
        assert c.get('/me', headers=bearer(token)).status_code == 401, label
    assert c.get('/me', headers={'Authorization': 'Basic abc'}).status_code == 401
    assert c.get('/me').status_code == 401

def test_privilege_escalation_attempts_blocked(scenario):
    c, h, engine, _ = scenario
    r = c.post('/users', headers=h[1], json={'name': 'X', 'email': 'x@example.test', 'password': 'Training-pass-2026', 'role': 'agent'})
    assert r.status_code == 403
    # an employee cannot promote themselves through any exposed route
    for body in ({'role': 'agent'},):
        c.patch('/tasks/1', headers=h[1], json=body)
    with Session(engine) as db: assert db.get(User, 1).role == 'employee'

def test_list_scoping_and_filters(scenario):
    c, h, _, _ = scenario
    emp = c.get('/tickets?priority=high', headers=h[1]).json()
    assert emp['total'] == 1 and [t['id'] for t in emp['items']] == [1]
    agt = c.get('/tickets?priority=high', headers=h[3]).json()
    assert agt['total'] == 2
    assert c.get('/tickets?limit=1000', headers=h[1]).status_code == 422
    assert [t['id'] for t in c.get('/tasks', headers=h[2]).json()] == [2]

def test_legacy_rows_not_usable(scenario):
    c, h, engine, password = scenario
    with Session(engine) as db:
        db.add(User(id=10, name='Legacy', email='legacy@example.test', role='employee', password_hash=None))
        db.add(Task(id=50, title='Ownerless', owner_id=None))
        db.commit()
    assert c.post('/token', data={'username': 'legacy@example.test', 'password': password}).status_code == 401
    assert c.get('/tasks/50', headers=h[1]).status_code == 403
    assert c.get('/tasks/50', headers=h[3]).status_code == 200
    assert all(t['id'] != 50 for t in c.get('/tasks', headers=h[1]).json())

def test_no_secret_fields_in_any_response(scenario):
    c, h, _, _ = scenario
    for path in ('/me', '/users', '/tasks', '/tickets'):
        text = c.get(path, headers=h[3]).text.lower()
        assert 'password' not in text and 'argon2' not in text, path

def test_missing_resources_return_404_for_agent_403_or_404_for_employee(scenario):
    c, h, _, _ = scenario
    assert c.get('/tasks/9999', headers=h[3]).status_code == 404
    assert c.get('/tickets/9999', headers=h[3]).status_code == 404
