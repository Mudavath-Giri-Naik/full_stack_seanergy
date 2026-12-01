"""Execute live HTTP checks without touching the seeded ticket records."""
import httpx, json
with httpx.Client(base_url='http://127.0.0.1:8000') as c:
    def show(method,path,**kw):
        r=c.request(method,path,**kw); print(f'{method:6} {path} -> {r.status_code}')
        if r.content: print(json.dumps(r.json(),ensure_ascii=False,indent=2))
        return r
    import sys
    if sys.argv[1]=='crud':
        i=show('POST','/tasks',json={'title':'Review migration','due_date':'2026-12-03'}).json()['id']
        show('GET','/tasks'); show('GET',f'/tasks/{i}')
        show('PUT',f'/tasks/{i}',json={'title':'Review API contract','completed':False})
        show('PATCH',f'/tasks/{i}',json={'completed':True}); show('DELETE',f'/tasks/{i}')
    elif sys.argv[1]=='errors':
        show('GET','/tasks/99999'); show('POST','/tasks',json={'title':''}); show('GET','/tickets?limit=0')
    else:
        show('GET','/tickets?status=open&priority=high&limit=1&offset=0'); show('GET','/tickets/1/comments')
