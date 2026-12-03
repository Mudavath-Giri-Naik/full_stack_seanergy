"""Authenticated SLA API check. Run via local_env.py; tokens and passwords are never printed."""
import json, os, sys, urllib.parse, urllib.request

BASE = os.environ.get('API_BASE', 'http://127.0.0.1:8013')


def call(path, token=None, data=None, method=None):
    headers = {'Authorization': 'Bearer ' + token} if token else {}
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'null')


def login(email, key):
    form = urllib.parse.urlencode({'username': email, 'password': os.environ[key]}).encode()
    with urllib.request.urlopen(urllib.request.Request(BASE + '/token', data=form)) as r:
        return json.loads(r.read())['access_token']


def show(label, status, body):
    print(f'{label} -> HTTP {status}')
    print(json.dumps(body, indent=2))


agent = login('agent@example.test', 'AGENT_PASSWORD')
employee = login('anita@example.test', 'EMPLOYEE_PASSWORD')
print('Authorization: Bearer <redacted>  (tokens obtained via POST /token; never printed)')
show('GET /tickets/sla-summary (anonymous)', *call('/tickets/sla-summary'))
show('GET /tickets/sla-summary (agent)', *call('/tickets/sla-summary', agent))
show('GET /tickets/sla-summary (employee anita)', *call('/tickets/sla-summary', employee))
status, page = call('/tickets?priority=high&limit=2', agent)
print(f'GET /tickets?priority=high&limit=2 (agent) -> HTTP {status}; total={page["total"]}')
for t in page['items']:
    print(json.dumps({k: t[k] for k in ('id', 'title', 'priority', 'status', 'created_at', 'due_at', 'overdue')}))
if '--detail' in sys.argv:
    tid = int(sys.argv[sys.argv.index('--detail') + 1])
    show(f'GET /tickets/{tid} (agent)', *call(f'/tickets/{tid}', agent))
