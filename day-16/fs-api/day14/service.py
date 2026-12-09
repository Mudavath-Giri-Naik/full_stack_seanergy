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
    raise RuntimeError('No enabled provider')
def validate_suggestion(raw):
    result=Triage.model_validate(raw)
    result.suggested_reply=mask(result.suggested_reply)
    if not result.suggested_reply.strip() or len(result.suggested_reply)>1000:
        raise ValueError('invalid reply')
    return result

def should_retry(attempt,exc):
    return attempt==1 and not isinstance(exc,(RuntimeError,KeyError,ImportError))

def suggest(title,description,invoke=None):
    invoke=invoke or call; started=time.monotonic(); tokens_in=tokens_out=0; result=None
    for attempts in (1,2):
        try:
            raw,ti,to=invoke(PROMPT,mask(title+'\n'+description),Triage)
            tokens_in+=ti; tokens_out+=to
            result=validate_suggestion(raw)
            break
        except Exception as exc:
            if should_retry(attempts,exc):
                time.sleep(.15); continue
            break
    valid=result is not None
    metrics={'provider':provider(),'attempts':attempts,'valid':valid,'input_tokens':tokens_in,'output_tokens':tokens_out,'latency_ms':round((time.monotonic()-started)*1000,1)}
    return {'mode':'suggestion' if valid else 'manual','suggestion':result.model_dump() if valid else None,'message':'Review before applying.' if valid else 'AI unavailable. Continue with manual triage.','metrics':metrics}
