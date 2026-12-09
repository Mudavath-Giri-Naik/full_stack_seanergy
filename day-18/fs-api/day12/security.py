import os
from datetime import datetime, timedelta, timezone
from typing import Annotated
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from day10.db import User, get_db

hasher = PasswordHasher()
oauth2 = OAuth2PasswordBearer(tokenUrl='token')
def secret():
    value = os.environ.get('JWT_SECRET', '')
    if len(value) < 32:
        raise RuntimeError('Set JWT_SECRET to a random secret of at least 32 characters')
    return value

def hash_password(password):
    return hasher.hash(password)

def verify(password, encoded):
    try:
        return hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError, TypeError):
        return False

def issue(user):
    now = datetime.now(timezone.utc)
    return jwt.encode({'sub': str(user.id), 'iat': now, 'exp': now + timedelta(minutes=30), 'iss': 'employee-support', 'aud': 'ticket-api'}, secret(), algorithm='HS256')

def current_user(token: Annotated[str, Depends(oauth2)], db: Annotated[Session, Depends(get_db)]):
    try:
        claims = jwt.decode(token, secret(), algorithms=['HS256'], issuer='employee-support', audience='ticket-api', options={'require':['sub','iat','exp','iss','aud']})
        user = db.get(User, int(claims['sub']))
        if user is not None and user.password_hash: return user
    except (jwt.InvalidTokenError, ValueError, TypeError):
        pass
    raise HTTPException(401, 'Invalid or expired credentials', headers={'WWW-Authenticate':'Bearer'})

Current = Annotated[User, Depends(current_user)]
def owner(user, owner_id):
    if user.role != 'agent' and user.id != owner_id:
        raise HTTPException(403, 'Access denied')

def agent(user):
    if user.role != 'agent': raise HTTPException(403, 'Agent role required')
