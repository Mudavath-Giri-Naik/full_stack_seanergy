import asyncio
from fastapi import APIRouter,Depends,HTTPException
from day14.routes import SummaryInput
from day14.service import call,mask
from day12.security import agent
from async_tasks.auth import current
router=APIRouter()
@router.post('/summarize')
async def summarize(body:SummaryInput,user=Depends(current)):
    agent(user)
    try:
        output,_,_=await asyncio.to_thread(call,'Summarize the support issue briefly.',mask(body.text))
        if not isinstance(output,str) or not output.strip():raise ValueError('Empty summary')
        return {'summary':mask(output)}
    except Exception:raise HTTPException(503,'Summarization unavailable')
