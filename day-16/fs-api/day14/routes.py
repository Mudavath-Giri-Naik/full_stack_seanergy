import json, os, logging, uuid
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from day12.security import Current, agent
from day14.service import suggest, mask, Triage, approved, provider
router=APIRouter(); log=logging.getLogger('day14')
class Input(BaseModel):
    title:str=Field(min_length=1,max_length=120)
    description:str=Field(min_length=1,max_length=2000)
class Decision(BaseModel):
    suggestion_id:str=Field(pattern=r'^[a-f0-9]{32}$')
    action: str=Field(pattern='^(accept|edit|manual)$')
    final:Triage
class Chat(BaseModel):
    message:str=Field(min_length=1,max_length=1000)
def audit(event):
    # Persist only operational metadata, never prompts, replies or secrets.
    path=Path(os.getenv('TRIAGE_LOG','triage-events.jsonl'))
    with path.open('a',encoding='utf-8') as f: f.write(json.dumps(event)+'\n')
@router.post('/ai/triage')
def triage(body:Input,user:Current):
    agent(user); result=suggest(body.title,body.description); ident=uuid.uuid4().hex
    audit({'event':'suggestion','id':ident,'actor':user.id,**result['metrics']}); return {**result,'suggestion_id':ident}
@router.post('/ai/decision')
def decision(body:Decision,user:Current):
    agent(user)
    # This is a review record, not an automatic ticket mutation.
    audit({'event':'decision','id':body.suggestion_id,'actor':user.id,'action':body.action,'category':body.final.category,'priority':body.final.priority})
    return {'saved':True}
@router.post('/chat')
def chat(body:Chat,user:Current):
    agent(user)
    def generate():
        try:
            approved(); text=mask(body.message); system='Answer general IT support questions briefly. Do not request personal information.'
            if provider()=='openai':
                from openai import OpenAI
                with OpenAI(timeout=12,max_retries=0).responses.stream(model=os.environ['OPENAI_MODEL'],instructions=system,input=text,max_output_tokens=300,store=False) as stream:
                    for event in stream:
                        if event.type=='response.output_text.delta': yield event.delta
            elif provider()=='anthropic':
                from anthropic import Anthropic
                with Anthropic(timeout=12,max_retries=0).messages.stream(model=os.environ['ANTHROPIC_MODEL'],system=system,messages=[{'role':'user','content':text}],max_tokens=300) as stream:
                    yield from stream.text_stream
            else: raise RuntimeError('Provider unavailable')
        except Exception: yield '\nAI unavailable. Please continue with manual support.'
    return StreamingResponse(generate(),media_type='text/plain',headers={'Cache-Control':'no-store','X-Accel-Buffering':'no'})

# Day 16: isolated summarization exercise using the same provider boundary.
from day14.service import call
class SummaryInput(BaseModel):
    text:str=Field(min_length=1,max_length=2000)
@router.post('/summarize')
def summarize(body:SummaryInput,user:Current):
    agent(user)
    try:
        output,_,_=call('Summarize the support issue briefly.',mask(body.text))
        if not isinstance(output,str) or not output.strip(): raise ValueError('Empty summary')
        return {'summary':mask(output)}
    except Exception:
        raise HTTPException(503,'Summarization unavailable')
