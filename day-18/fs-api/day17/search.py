import hashlib, math, os, re, threading
from pathlib import Path
from sqlalchemy import select
from day10.db import Ticket
from day14.service import mask

LOCK=threading.Lock()
class Embeddings:
    def __init__(self):
        self.mode=os.getenv('EMBEDDING_MODE','disabled')
        self.model=os.getenv('EMBEDDING_MODEL','text-embedding-3-small')
    def __call__(self,texts):
        if self.mode=='fixture':
            # Deterministic lexical vectors for tests only; not semantic model output.
            out=[]
            for text in texts:
                v=[0.0]*256
                for word in re.findall(r'[a-z0-9]+',text.lower()):
                    v[int.from_bytes(hashlib.sha256(word.encode()).digest()[:4],'big')%256]+=1
                norm=math.sqrt(sum(x*x for x in v)) or 1
                out.append([x/norm for x in v])
            return out
        if self.mode!='openai' or os.getenv('LLM_APPROVED')!='1':
            raise RuntimeError('Embedding provider is not enabled')
        from openai import OpenAI
        response=OpenAI(timeout=10,max_retries=0).embeddings.create(model=self.model,input=[mask(t) for t in texts])
        return [r.embedding for r in sorted(response.data,key=lambda x:x.index)]

class ChromaIndex:
    def rank(self, rows, query, embed):
        import chromadb
        # Per-request collection: no stale or cross-user records, no global writes.
        # Suitable for the small training corpus, not a large production index.
        client=chromadb.EphemeralClient()
        import uuid
        name='tickets-'+uuid.uuid4().hex
        with LOCK:
            c=client.create_collection(name,metadata={'hnsw:space':'cosine'})
            try:
                ids=[str(r.id) for r in rows]
                vectors=embed([mask(r.title+' '+r.description) for r in rows]+[mask(query)])
                c.add(ids=ids,embeddings=vectors[:-1])
                result=c.query(query_embeddings=[vectors[-1]],n_results=min(3,len(ids)),include=['distances'])
                return [(int(i),round(max(-1,min(1,1-float(dist))),4)) for i,dist in zip(result['ids'][0],result['distances'][0])]
            finally: client.delete_collection(name)

def search(db,user,query,exclude=None,embed=None,index=None):
    q=select(Ticket).where(Ticket.status=='resolved')
    if user.role!='agent': q=q.where(Ticket.user_id==user.id)
    if exclude is not None: q=q.where(Ticket.id!=exclude)
    rows=db.scalars(q.order_by(Ticket.id)).all()
    if not rows: return []
    if len(rows)>500: raise RuntimeError('Training index capacity exceeded')
    by_id={r.id:r for r in rows}
    return [{'id':i,'title':by_id[i].title,'description':by_id[i].description,'score':s} for i,s in (index or ChromaIndex()).rank(rows,query,embed or Embeddings()) if i in by_id][:3]
