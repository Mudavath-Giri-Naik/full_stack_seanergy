"""Profile day17.search phases (cold vs warm). Fixture embeddings; no network."""
import os, sys, time
os.environ.setdefault('EMBEDDING_MODE', 'fixture')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'fs-api'))
from types import SimpleNamespace
t = time.perf_counter(); import chromadb; print(f'import chromadb          {1000*(time.perf_counter()-t):8.1f} ms')
t = time.perf_counter(); import day17.search as s; print(f'import day17.search      {1000*(time.perf_counter()-t):8.1f} ms')
rows = [SimpleNamespace(id=i, title=f'title {i} vpn', description='desc network printer ' * 3) for i in range(1, 11)]
emb = s.Embeddings()
t = time.perf_counter(); emb(['x'] * 11); print(f'embed 11 texts (fixture) {1000*(time.perf_counter()-t):8.1f} ms')
if hasattr(s,'warm'):
    t = time.perf_counter(); s.warm(); print(f'startup warm()           {1000*(time.perf_counter()-t):8.1f} ms (paid once at server start)')
for label in ('cold rank #1', 'warm rank #2', 'warm rank #3'):
    t = time.perf_counter(); s.ChromaIndex().rank(rows, 'vpn drops', emb); print(f'{label:<24} {1000*(time.perf_counter()-t):8.1f} ms')
