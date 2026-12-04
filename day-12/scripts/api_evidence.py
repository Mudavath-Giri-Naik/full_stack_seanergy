"""Exercise only the local training API; log status codes, never credentials or bearer tokens."""
import os, sys, secrets, json
from pathlib import Path
import httpx, jwt
from sqlalchemy.orm import Session
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'fs-api'))
from day10.db import engine, User
from sqlalchemy import select
base=os.environ.get('DAY12_API_URL','http://127.0.0.1:8012')
with httpx.Client(base_url=base,timeout=15) as c:
    email=f'practice-{secrets.token_hex(4)}@example.test'
    pwd=secrets.token_urlsafe(24)
    r=c.post('/register',json={'name':'Practice Employee','email':email,'password':pwd,'role':'agent'}); r.raise_for_status()
    assert r.json()['role']=='employee' and 'password_hash' not in r.json()
    print('REGISTER:',r.status_code,'role:',r.json()['role'],'password fields returned: none')
    with Session(engine) as db:
        u=db.scalar(select(User).where(User.email==email)); assert u.password_hash.startswith('$argon2id$') and u.password_hash!=pwd
        print('DATABASE: Argon2id hash stored; plaintext not stored')
    def login(email,password):
        r=c.post('/token',data={'username':email,'password':password});r.raise_for_status();return r.json()['access_token']
    token=login(email,pwd)
    print('LOGIN: 200; /me:',c.get('/me',headers={'Authorization':'Bearer '+token}).status_code)
    print('WRONG PASSWORD:',c.post('/token',data={'username':email,'password':'incorrect'}).status_code)
    # Decode the local token without printing it; signature verified before claims are displayed.
    print('JWT HEADER:',json.dumps(jwt.get_unverified_header(token)))
    print('JWT CLAIMS:',json.dumps(jwt.decode(token,os.environ['JWT_SECRET'],algorithms=['HS256'],audience='ticket-api',issuer='employee-support')))
    a={'Authorization':'Bearer '+login('anita@example.test',os.environ['EMPLOYEE_PASSWORD'])}
    b={'Authorization':'Bearer '+login('ravi@example.test',os.environ['SECOND_EMPLOYEE_PASSWORD'])}
    g={'Authorization':'Bearer '+login('agent@example.test',os.environ['AGENT_PASSWORD'])}
    r=c.post('/tasks',headers=b,json={'title':'Review printer access'});r.raise_for_status();tid=r.json()['id']
    for label,headers,status in [('anonymous',{},401),('other employee',a,403),('owner',b,200),('agent',g,200)]:
        r=c.patch(f'/tasks/{tid}',headers=headers,json={'completed':True});print(f'PATCH /tasks/{tid} | {label} | HTTP {r.status_code}');assert r.status_code==status
    for label,headers in [('employee',a),('agent',g)]:
        r=c.get('/tickets',headers=headers);r.raise_for_status();print(f'{label} ticket list | HTTP {r.status_code} | total={r.json()["total"]}')
    print('Local API checks passed.')
