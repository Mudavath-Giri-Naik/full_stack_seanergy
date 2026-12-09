from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from day10.db import get_db, Ticket
from day12.security import Current, owner
from day17.search import search
router=APIRouter()
class SearchIn(BaseModel):
    query:str=Field(min_length=1,max_length=2000)
    exclude_ticket_id:int|None=Field(default=None,gt=0)
@router.post('/knowledge/similar')
def similar(body:SearchIn,user:Current,db:Annotated[Session,Depends(get_db)]):
    if body.exclude_ticket_id is not None:
        t=db.get(Ticket,body.exclude_ticket_id)
        if t is None: raise HTTPException(404,'Ticket not found')
        owner(user,t.user_id)
    if not body.query.strip(): raise HTTPException(422,'Query required')
    try: return {'items':search(db,user,body.query,body.exclude_ticket_id)}
    except Exception: raise HTTPException(503,'Knowledge search unavailable; continue manually')
