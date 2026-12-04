import os, re, json, time
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Category=Literal['access','network','hardware','software','other']
Priority=Literal['low','medium','high']
class Triage(BaseModel):
    model_config=ConfigDict(extra='forbid')
    category:Category
    priority:Priority
    suggested_reply:str
class EmailExtraction(BaseModel):
    model_config=ConfigDict(extra='forbid')
    name:str
    company:str
    intent:str
PROMPT=(Path(__file__).parent/'prompts'/'triage.txt').read_text()
def mask(text):
    text=re.sub(r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b','[EMAIL]',text,flags=re.I)
    return re.sub(r'(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)', '[PHONE]',text)
def provider(): return os.getenv('LLM_PROVIDER','disabled')
def approved():
    if os.getenv('LLM_APPROVED')!='1': raise RuntimeError('Provider approval required')
def call(system,text,schema=None,kind=None):
    approved(); kind=kind or provider()
    if kind=='openai':
        from openai import OpenAI
        client=OpenAI(timeout=12,max_retries=0); kwargs=dict(model=os.environ['OPENAI_MODEL'],instructions=system,input=text,max_output_tokens=500,store=False)
        if schema:
            result=client.responses.parse(**kwargs,text_format=schema); output=result.output_parsed
        else:
            result=client.responses.create(**kwargs); output=result.output_text
        return output,result.usage.input_tokens,result.usage.output_tokens
    if kind=='anthropic':
        from anthropic import Anthropic
        client=Anthropic(timeout=12,max_retries=0); kwargs=dict(model=os.environ['ANTHROPIC_MODEL'],system=system,messages=[{'role':'user','content':text}],max_tokens=500)
        if schema: kwargs['output_config']={'format':{'type':'json_schema','schema':schema.model_json_schema()}}
        result=client.messages.create(**kwargs); output=''.join(b.text for b in result.content if b.type=='text')
        return schema.model_validate_json(output) if schema else output,result.usage.input_tokens,result.usage.output_tokens
    if kind=='gemini':
        output,result=gemini_generate(system,text,schema,500)
        usage=result.usage_metadata
        return output,usage.prompt_token_count or 0,usage.candidates_token_count or 0
    raise RuntimeError('No enabled provider')
KEY_ERRORS=(401,403,429)  # invalid key or exhausted quota: move to the next configured key
_key_index=0
def gemini_keys():
    names=['GEMINI_API_KEY']+[f'GEMINI_API_KEY{i}' for i in range(1,10)]
    return [os.environ[n] for n in names if os.environ.get(n)]
def gemini_client():
    from google import genai
    from google.genai import types
    keys=gemini_keys()
    if not keys: raise RuntimeError('No Gemini key configured')
    return genai.Client(api_key=keys[_key_index%len(keys)],http_options=types.HttpOptions(timeout=30000)),types
def gemini_failover(fn):
    """Run fn(client,types); on a key or quota error try the next configured key once each."""
    global _key_index
    from google.genai import errors
    for _ in range(max(1,len(gemini_keys()))):
        client,types=gemini_client()
        try: return fn(client,types)
        except errors.ClientError as exc:
            if exc.code not in KEY_ERRORS: raise
            last=exc; _key_index+=1
    raise last
def gemini_config(types,system,max_tokens,schema=None):
    # Thinking is disabled so the output budget goes to the visible answer and latency stays low.
    cfg=dict(system_instruction=system,max_output_tokens=max_tokens,thinking_config=types.ThinkingConfig(thinking_budget=0))
    if schema: cfg.update(response_mime_type='application/json',response_json_schema=schema.model_json_schema())
    return types.GenerateContentConfig(**cfg)
def gemini_generate(system,text,schema,max_tokens):
    result=gemini_failover(lambda client,types: client.models.generate_content(model=os.environ['GEMINI_MODEL'],contents=text,config=gemini_config(types,system,max_tokens,schema)))
    return (schema.model_validate_json(result.text) if schema else result.text),result
def gemini_stream(system,text,max_tokens):
    """Yield text chunks; key failover happens before the first chunk is produced."""
    def start(client,types):
        it=iter(client.models.generate_content_stream(model=os.environ['GEMINI_MODEL'],contents=text,config=gemini_config(types,system,max_tokens)))
        return it,next(it,None)
    it,first=gemini_failover(start)
    if first and first.text: yield first.text
    for chunk in it:
        if chunk.text: yield chunk.text
async def gemini_stream_async(system,text,max_tokens):
    global _key_index
    from google.genai import errors
    for _ in range(max(1,len(gemini_keys()))):
        client,types=gemini_client()
        try:
            stream=await client.aio.models.generate_content_stream(model=os.environ['GEMINI_MODEL'],contents=text,config=gemini_config(types,system,max_tokens))
            first=await stream.__anext__()
        except errors.ClientError as exc:
            if exc.code not in KEY_ERRORS: raise
            _key_index+=1; continue
        if first.text: yield first.text
        async for chunk in stream:
            if chunk.text: yield chunk.text
        return
    raise RuntimeError('All Gemini keys rejected')
def suggest(title,description,invoke=None):
    invoke=invoke or call; started=time.monotonic(); attempts=0; tokens_in=tokens_out=0; valid=False
    for attempts in (1,2):
        try:
            raw,ti,to=invoke(PROMPT,mask(title+'\n'+description),Triage)
            tokens_in+=ti; tokens_out+=to
            result=Triage.model_validate(raw); result.suggested_reply=mask(result.suggested_reply)
            if not result.suggested_reply.strip() or len(result.suggested_reply)>1000: raise ValueError('invalid reply')
            valid=True; break
        except Exception as exc:
            if attempts==1 and not isinstance(exc,(RuntimeError,KeyError,ImportError)):
                time.sleep(.15); continue
            break
    metrics={'provider':provider(),'attempts':attempts,'valid':valid,'input_tokens':tokens_in,'output_tokens':tokens_out,'latency_ms':round((time.monotonic()-started)*1000,1)}
    return {'mode':'suggestion' if valid else 'manual','suggestion':result.model_dump() if valid else None,'message':'Review before applying.' if valid else 'AI unavailable. Continue with manual triage.','metrics':metrics}
