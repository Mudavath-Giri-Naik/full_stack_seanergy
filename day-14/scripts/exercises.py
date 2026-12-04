"""Run live exercises only with approved provider credentials; no secret output."""
import sys, os, json, asyncio, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fs-api'))
from day14.service import call, EmailExtraction, approved, mask, provider
SYSTEM='You are an IT support assistant. Give a concise, safe answer.'
QUESTION='What should an employee check when a VPN connection fails?'
EMAILS=['Name: Alex Example; Company: Northwind Labs; Please arrange a product demo.', 'Name: Jamie Example; Company: Contoso Training; Request a refund.', 'Name: Taylor Example; Company: Fabrikam Lab; Request a password reset.', 'Name: Morgan Example; Company: Alpine Practice; Ask for pricing.', 'Name: Casey Example; Company: Adventure Training; Report a delayed delivery.']
def report(started,first,chunks):
 print(); print(f"[{provider()} {os.environ.get(provider().upper()+'_MODEL','')}] chunks={chunks} first_chunk_ms={round((first-started)*1000) if first else None} total_ms={round((time.monotonic()-started)*1000)}")
def gemini_stream_sync():
 from day14.service import gemini_stream
 started=time.monotonic(); first=None; chunks=0
 for text in gemini_stream(SYSTEM,QUESTION,300):
  first=first or time.monotonic(); chunks+=1; print(text,end='',flush=True)
 report(started,first,chunks)
async def gemini_stream_async():
 from day14.service import gemini_stream_async as stream
 started=time.monotonic(); first=None; chunks=0
 async for text in stream(SYSTEM,QUESTION,300):
  first=first or time.monotonic(); chunks+=1; print(text,end='',flush=True)
 report(started,first,chunks)
async def async_stream():
 if provider()=='gemini': return await gemini_stream_async()
 from openai import AsyncOpenAI
 client=AsyncOpenAI(timeout=12,max_retries=0)
 async with client.responses.stream(model=os.environ['OPENAI_MODEL'],instructions=SYSTEM,input=QUESTION,max_output_tokens=300,store=False) as stream:
  async for event in stream:
   if event.type=='response.output_text.delta': print(event.delta,end='',flush=True)
 print()
def sync_stream():
 if provider()=='gemini': return gemini_stream_sync()
 from openai import OpenAI
 with OpenAI(timeout=12,max_retries=0).responses.stream(model=os.environ['OPENAI_MODEL'],instructions=SYSTEM,input=QUESTION,max_output_tokens=300,store=False) as stream:
  for event in stream:
   if event.type=='response.output_text.delta': print(event.delta,end='',flush=True)
 print()
def run(mode):
 approved()
 if mode in ('anthropic','openai','gemini'):
  started=time.monotonic(); output,i,o=call(SYSTEM,QUESTION,kind=mode)
  print(json.dumps({'provider':mode,'model':os.environ.get(mode.upper()+'_MODEL'),'question':QUESTION,'text':output,'input_tokens':i,'output_tokens':o,'latency_ms':round((time.monotonic()-started)*1000)},indent=2))
 elif mode=='emails':
  for i,email in enumerate(EMAILS,1):
   out,ti,to=call('Extract only the stated name, company and intent from fictional email text.',mask(email),EmailExtraction); print(json.dumps({'case':i,**EmailExtraction.model_validate(out).model_dump(),'input_tokens':ti,'output_tokens':to}))
 elif mode=='sync': sync_stream()
 elif mode=='async': asyncio.run(async_stream())
 else: raise ValueError('Use anthropic, openai, gemini, emails, sync or async')
def transient(exc):
 code=getattr(exc,'code',None)
 return (isinstance(code,int) and code>=500) or type(exc).__name__ in ('ReadTimeout','ReadError','ConnectError','RemoteProtocolError','ConnectTimeout')
def run_with_retry(mode,attempts=3):
 # Temporary provider/network failures are retried visibly; every failed attempt is printed.
 for n in range(1,attempts+1):
  try: return run(mode)
  except Exception as exc:
   if n==attempts or not transient(exc): raise
   print(); print(f"[attempt {n} failed: {type(exc).__name__} {getattr(exc,'code','') or ''}; retrying in {5*n}s]",flush=True); time.sleep(5*n)
if __name__=='__main__':
 try: run_with_retry(sys.argv[1])
 except Exception as e: print('Exercise unavailable:',type(e).__name__,'(check approved provider, model, network and credentials).');raise SystemExit(1)
