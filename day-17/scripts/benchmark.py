import asyncio,sys,time,json,math
import httpx
async def measure(url,headers,method='GET',payload=None,n=60,concurrency=10):
    sem=asyncio.Semaphore(concurrency); times=[]; errors=[]
    async with httpx.AsyncClient(timeout=30) as c:
        async def one():
            async with sem:
                start=time.perf_counter()
                try:
                    r=await c.request(method,url,headers=headers,json=payload);r.raise_for_status()
                except Exception as e:errors.append(str(e))
                times.append((time.perf_counter()-start)*1000)
        await asyncio.gather(*(one() for _ in range(n)))
    return {'url':url,'requests':n,'concurrency':concurrency,'errors':len(errors),'p95_ms':round(sorted(times)[math.ceil(.95*n)-1],2),'mean_ms':round(sum(times)/n,2)}
if __name__=='__main__':
    import os
    url=sys.argv[1]; token=os.getenv('BENCHMARK_TOKEN'); headers={'Authorization':'Bearer '+token} if token else {}
    if 'knowledge/similar' in url and not token:
        r=httpx.post(url.split('/knowledge/')[0]+'/token',data={'username':'agent@example.test','password':os.environ['AGENT_PASSWORD']});r.raise_for_status();headers={'Authorization':'Bearer '+r.json()['access_token']}
    print(json.dumps(asyncio.run(measure(url,headers,'POST' if 'knowledge/similar' in url else 'GET',{'query':'VPN disconnect'} if 'knowledge/similar' in url else None,int(os.getenv('BENCH_N','60')),int(os.getenv('BENCH_CONCURRENCY','10')))),indent=2))
