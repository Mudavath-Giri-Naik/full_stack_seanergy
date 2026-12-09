import httpx
with httpx.Client(base_url='http://127.0.0.1:8001') as c:
    def req(m,p,**kw):
        r=c.request(m,p,**kw); print(f'{m:6} {p:16} {r.status_code} {r.text}'); return r
    i=req('POST','/tasks',json={'title':'Review backend'}).json()['id']
    req('GET','/tasks'); req('GET',f'/tasks/{i}'); req('PUT',f'/tasks/{i}',json={'title':'Review backend','completed':True}); req('DELETE',f'/tasks/{i}'); req('GET',f'/tasks/{i}'); req('POST','/tasks',json={'title':''})
    r=c.get('/docs'); print(f'GET /docs        {r.status_code} (Swagger HTML response)')
