import asyncio, jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from day10.db import User
from day10.api import Register,UserOut,TokenOut
from day12.security import hash_password,verify,issue,secret,oauth2
from async_tasks.db import db
router=APIRouter()
async def current(token=Depends(oauth2),session=Depends(db)):
    try:
        claims=jwt.decode(token,secret(),algorithms=['HS256'],issuer='employee-support',audience='ticket-api',options={'require':['sub','iat','exp','iss','aud']})
        user=await session.get(User,int(claims['sub']))
        if user and user.password_hash:return user
    except (jwt.InvalidTokenError,ValueError,TypeError):pass
    raise HTTPException(401,'Invalid credentials')
@router.post('/register',response_model=UserOut,status_code=201)
async def register(body:Register,session=Depends(db)):
    from sqlalchemy.exc import IntegrityError
    user=User(name=body.name,email=body.email.lower(),role='employee',password_hash=await asyncio.to_thread(hash_password,body.password))
    session.add(user)
    try: await session.commit()
    except IntegrityError:
        await session.rollback();raise HTTPException(409,'Email already exists')
    await session.refresh(user);return user
@router.post('/token',response_model=TokenOut)
async def login(form:OAuth2PasswordRequestForm=Depends(),session=Depends(db)):
    user=await session.scalar(select(User).where(User.email==form.username.lower()))
    if not user or not user.password_hash or not await asyncio.to_thread(verify,form.password,user.password_hash):raise HTTPException(401,'Invalid credentials')
    return {'access_token':issue(user),'token_type':'bearer'}
@router.get('/me',response_model=UserOut)
async def me(user=Depends(current)):return user
