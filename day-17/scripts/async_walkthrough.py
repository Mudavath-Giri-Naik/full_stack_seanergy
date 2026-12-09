"""Exercise async_tasks on :8019 (register/login/CRUD/401/403/summarize). Never prints secrets."""
import json, secrets, httpx
b = 'http://localhost:8019'
def show(label, r):
    body = r.text if r.status_code != 200 or len(r.text) < 200 else r.text[:200]
    print(f'{label:<38} -> {r.status_code} {body[:120]}')
with httpx.Client(base_url=b) as c:
    pw = secrets.token_urlsafe(16)
    users = {}
    for n in ('a', 'b'):
        email = f'async_{n}_{secrets.token_hex(3)}@example.test'
        show(f'register user {n}', c.post('/register', json={'name': f'Async {n.upper()}', 'email': email, 'password': pw}))
        t = c.post('/token', data={'username': email, 'password': pw}); show(f'login user {n}', type('R', (), {'status_code': t.status_code, 'text': '<token redacted>'})())
        users[n] = {'Authorization': 'Bearer ' + t.json()['access_token']}
    show('GET /tasks without token', c.get('/tasks'))
    show('GET /me with token', c.get('/me', headers=users['a']))
    r = c.post('/tasks', headers=users['a'], json={'title': 'async task'}); show('POST /tasks (A)', r)
    tid = r.json()['id']
    show('GET /tasks (A)', c.get('/tasks', headers=users['a']))
    show(f'GET /tasks/{tid} (A)', c.get(f'/tasks/{tid}', headers=users['a']))
    show(f'PATCH /tasks/{tid} (A)', c.patch(f'/tasks/{tid}', headers=users['a'], json={'completed': True}))
    show(f'GET /tasks/{tid} as other user (B)', c.get(f'/tasks/{tid}', headers=users['b']))
    show('GET /tasks/999999 (A)', c.get('/tasks/999999', headers=users['a']))
    show('POST /summarize as employee', c.post('/summarize', headers=users['a'], json={'text': 'VPN drops'}))
    show(f'DELETE /tasks/{tid} (A)', c.delete(f'/tasks/{tid}', headers=users['a']))
    show(f'GET /tasks/{tid} after delete', c.get(f'/tasks/{tid}', headers=users['a']))
    # agent with disabled provider
    import os
    if os.getenv('AGENT_PASSWORD'):
        t = c.post('/token', data={'username': 'agent@example.test', 'password': os.environ['AGENT_PASSWORD']})
        print('agent login ->', t.status_code)
        if t.is_success:
            show('POST /summarize as agent (disabled)', c.post('/summarize', headers={'Authorization': 'Bearer ' + t.json()['access_token']}, json={'text': 'VPN drops repeatedly'}))
