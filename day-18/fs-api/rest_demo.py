from fastapi import FastAPI, Response
from fastapi.testclient import TestClient
app = FastAPI()
@app.get('/posts/1')
def get_post(): return {'id':1,'title':'Sample'}
@app.post('/posts',status_code=201)
def create_post(body:dict): return {'id':101,**body}
@app.put('/posts/1')
def replace_post(body:dict): return {'id':1,**body}
@app.delete('/posts/1')
def delete_post(): return {}
if __name__ == '__main__':
    client=TestClient(app)
    for method,path,body in [('GET','/posts/1',None),('POST','/posts',{'title':'New'}),('PUT','/posts/1',{'title':'Updated'}),('DELETE','/posts/1',None)]:
        r=client.request(method,path,**({'json':body} if body else {}))
        print(method,path,r.status_code,'content-type:',r.headers.get('content-type'),r.json())
