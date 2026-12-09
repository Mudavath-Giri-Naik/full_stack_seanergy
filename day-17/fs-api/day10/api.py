from datetime import date, datetime, timedelta
from day13.sla import utcnow, as_utc, deadline, is_overdue, HOURS, ACTIVE
from typing import Annotated, Literal
from fastapi import FastAPI, Depends, Query, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ConfigDict, StringConstraints, computed_field
from sqlalchemy import select, func, and_, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from day12.security import Current, owner, agent, hash_password, verify, issue
from day10.db import Task, User, Ticket, Comment, get_db
problem_schema={'type':'object','required':['type','title','status','detail','code'],'properties':{'type':{'type':'string'},'title':{'type':'string'},'status':{'type':'integer'},'detail':{'type':'string'},'code':{'type':'string'}}}
import os
from contextlib import asynccontextmanager
@asynccontextmanager
async def lifespan(_app):
    if os.getenv('EMBEDDING_MODE') in ('fixture','openai'):  # warm Chroma so the first similar-ticket request is not cold
        try:
            from day17.search import warm
            warm()
        except Exception: pass
    yield
app=FastAPI(lifespan=lifespan, title='Ticket Management API', version='1.2.0', responses={code:{'description':label,'content':{'application/problem+json':{'schema':problem_schema}}} for code,label in [(404,'Not Found'),(409,'Conflict'),(422,'Validation Error')]})
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"], allow_headers=["Content-Type", "Authorization"])
DB=Annotated[Session,Depends(get_db)]
Title=Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=120)]
Priority=Literal['low','medium','high']
Status=Literal['open','in_progress','resolved','closed']
class TaskIn(BaseModel):
    title: Title
    completed: bool=False
    due_date: date | None=None
class TaskPatch(BaseModel):
    title: Title | None=None
    completed: bool | None=None
    due_date: date | None=None
class TaskOut(TaskIn):
    model_config=ConfigDict(from_attributes=True)
    id:int
class UserIn(BaseModel):
    name:Title
    email:str=Field(pattern=r'^[^\s@]+@[^\s@]+\.[^\s@]+$',max_length=200)
class UserOut(UserIn):
    model_config=ConfigDict(from_attributes=True)
    id:int
    role:Literal['employee','agent']
class Register(UserIn):
    password:str=Field(min_length=12,max_length=128)
class TokenOut(BaseModel):
    access_token:str
    token_type:str='bearer'
class TicketIn(BaseModel):
    title:Title
    description:str=Field(min_length=1,max_length=2000)
    priority:Priority
    category:Literal['access','network','hardware','software','other']='other'
    user_id:int=Field(gt=0)
class TicketOut(TicketIn):
    model_config=ConfigDict(from_attributes=True)
    id:int
    status:Status
    created_at:datetime
    @computed_field
    @property
    def due_at(self)->datetime: return deadline(self.created_at,self.priority)
    @computed_field
    @property
    def overdue(self)->bool: return is_overdue(self.created_at,self.priority,self.status,utcnow())
    @computed_field
    @property
    def tracking_started_at(self)->datetime: return as_utc(self.created_at)
class TicketPatch(BaseModel):
    title:Title|None=None
    description:str|None=Field(default=None,min_length=1,max_length=2000)
    priority:Priority|None=None
    status:Status|None=None
class Page(BaseModel):
    items:list[TicketOut]
    total:int
    offset:int
    limit:int
class CommentIn(BaseModel):
    user_id:int=Field(gt=0)
    body:str=Field(min_length=1,max_length=1000)
class CommentOut(CommentIn):
    model_config=ConfigDict(from_attributes=True)
    id:int
    ticket_id:int
class TaskNotFound(Exception): pass
def problem(status,title,detail,code):
    return JSONResponse(status_code=status,media_type='application/problem+json',content={'type':'about:blank','title':title,'status':status,'detail':detail,'code':code})
@app.exception_handler(TaskNotFound)
async def task_error(request,exc): return problem(404,'Not Found','Task not found','task_not_found')
@app.exception_handler(RequestValidationError)
async def validation(request,exc): return problem(422,'Unprocessable Content','Request validation failed','validation_error')
@app.exception_handler(HTTPException)
async def http_error(request,exc):
    response=problem(exc.status_code,{401:'Unauthorized',403:'Forbidden',404:'Not Found',409:'Conflict',422:'Unprocessable Content'}.get(exc.status_code,'Request failed'),str(exc.detail),f'http_{exc.status_code}')
    if exc.headers: response.headers.update(exc.headers)
    return response
def find(db,model,id):
    obj=db.get(model,id)
    if obj is None:
        if model is Task: raise TaskNotFound()
        raise HTTPException(404,f'{model.__name__} not found')
    return obj
def save(db,obj):
    db.add(obj)
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409,'Resource conflicts with existing data')
    db.refresh(obj); return obj
def patch(db,obj,body,nullable=()):
    for key,value in body.model_dump(exclude_unset=True).items():
        if value is None and key not in nullable: raise HTTPException(422,f'{key} cannot be null')
        setattr(obj,key,value)
    return save(db,obj)
@app.post('/register',response_model=UserOut,status_code=201)
def register(body:Register,db:DB):
    return save(db,User(name=body.name,email=body.email.lower(),password_hash=hash_password(body.password),role='employee'))
@app.post('/token',response_model=TokenOut)
def login(form:Annotated[OAuth2PasswordRequestForm,Depends()],db:DB):
    user=db.scalar(select(User).where(User.email==form.username.lower()))
    if not user or not user.password_hash or not verify(form.password,user.password_hash):
        raise HTTPException(401,'Invalid credentials',headers={'WWW-Authenticate':'Bearer'})
    return {'access_token':issue(user),'token_type':'bearer'}
@app.get('/me',response_model=UserOut)
def me(user:Current): return user

def owned_task(db,id,user):
    obj=find(db,Task,id); owner(user,obj.owner_id); return obj

def owned_ticket(db,id,user):
    obj=find(db,Ticket,id); owner(user,obj.user_id); return obj

@app.get('/tasks',response_model=list[TaskOut])
def list_tasks(db:DB,user:Current):
    q=select(Task)
    if user.role!='agent': q=q.where(Task.owner_id==user.id)
    return db.scalars(q.order_by(Task.id)).all()
@app.get('/tasks/{id}',response_model=TaskOut)
def get_task(id:int,db:DB,user:Current): return owned_task(db,id,user)
@app.post('/tasks',response_model=TaskOut,status_code=201)
def create_task(body:TaskIn,db:DB,user:Current): return save(db,Task(owner_id=user.id,**body.model_dump()))
@app.put('/tasks/{id}',response_model=TaskOut)
def replace_task(id:int,body:TaskIn,db:DB,user:Current):
    obj=owned_task(db,id,user)
    for k,v in body.model_dump().items(): setattr(obj,k,v)
    return save(db,obj)
@app.patch('/tasks/{id}',response_model=TaskOut)
def update_task(id:int,body:TaskPatch,db:DB,user:Current): return patch(db,owned_task(db,id,user),body,('due_date',))
@app.delete('/tasks/{id}',status_code=204)
def delete_task(id:int,db:DB,user:Current): db.delete(owned_task(db,id,user)); db.commit()
@app.get('/users',response_model=list[UserOut])
def list_users(db:DB,user:Current):
    if user.role!='agent': return [user]
    return db.scalars(select(User).order_by(User.id)).all()
@app.post('/users',response_model=UserOut,status_code=201)
def create_user(body:Register,db:DB,user:Current):
    agent(user); return register(body,db)
@app.post('/tickets',response_model=TicketOut,status_code=201)
def create_ticket(body:TicketIn,db:DB,user:Current):
    owner(user,body.user_id); find(db,User,body.user_id); return save(db,Ticket(**body.model_dump()))
@app.get('/tickets',response_model=Page)
def list_tickets(db:DB,user:Current,status:Status|None=None,priority:Priority|None=None,offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100)):
    q=select(Ticket)
    if user.role!='agent': q=q.where(Ticket.user_id==user.id)
    if status is not None: q=q.where(Ticket.status==status)
    if priority is not None: q=q.where(Ticket.priority==priority)
    total=db.scalar(select(func.count()).select_from(q.subquery()))
    return {'items':db.scalars(q.order_by(Ticket.id).offset(offset).limit(limit)).all(),'total':total,'offset':offset,'limit':limit}
@app.get('/tickets/sla-summary')
def sla_summary(db:DB,user:Current):
    now=utcnow()
    scope=[] if user.role=='agent' else [Ticket.user_id==user.id]
    active=Ticket.status.in_(ACTIVE)
    late=or_(*[and_(Ticket.priority==p,Ticket.created_at<now-timedelta(hours=h)) for p,h in HOURS.items()])
    def count(*extra): return db.scalar(select(func.count()).select_from(Ticket).where(*scope,*extra))
    return {'total':count(),'active':count(active),'overdue':count(active,late),'completed':count(Ticket.status.in_(('resolved','closed')))}
@app.get('/tickets/{id}',response_model=TicketOut)
def get_ticket(id:int,db:DB,user:Current): return owned_ticket(db,id,user)
@app.patch('/tickets/{id}',response_model=TicketOut)
def update_ticket(id:int,body:TicketPatch,db:DB,user:Current):
    obj=owned_ticket(db,id,user)
    if body.status is not None: agent(user)
    return patch(db,obj,body)
@app.delete('/tickets/{id}',status_code=204)
def delete_ticket(id:int,db:DB,user:Current): db.delete(owned_ticket(db,id,user)); db.commit()
@app.post('/tickets/{id}/comments',response_model=CommentOut,status_code=201)
def add_comment(id:int,body:CommentIn,db:DB,user:Current):
    owned_ticket(db,id,user)
    if body.user_id!=user.id: raise HTTPException(403,'Cannot impersonate comment author')
    return save(db,Comment(ticket_id=id,user_id=user.id,body=body.body))
@app.get('/tickets/{id}/comments',response_model=list[CommentOut])
def get_comments(id:int,db:DB,user:Current):
    owned_ticket(db,id,user); return db.scalars(select(Comment).where(Comment.ticket_id==id).order_by(Comment.id)).all()

from day14.routes import router as ai_router
app.include_router(ai_router)

from day17.routes import router as knowledge_router
app.include_router(knowledge_router)
