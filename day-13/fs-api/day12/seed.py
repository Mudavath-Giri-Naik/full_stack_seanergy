"""Provision local-only training accounts. Passwords are supplied via environment."""
import os
from sqlalchemy import select
from sqlalchemy.orm import Session
from day10.db import engine, User, Ticket
from day12.security import hash_password

def seed():
    with Session(engine) as db:
        for name,email,role,key in [('Anita Rao','anita@example.test','employee','EMPLOYEE_PASSWORD'),('Ravi Kumar','ravi@example.test','employee','SECOND_EMPLOYEE_PASSWORD'),('Support Agent','agent@example.test','agent','AGENT_PASSWORD')]:
            password=os.environ[key]
            if len(password)<12: raise ValueError('Training password must contain at least 12 characters')
            user=db.scalar(select(User).where(User.email==email))
            if not user:
                user=User(name=name,email=email); db.add(user); db.flush()
            user.role=role; user.password_hash=hash_password(password)
            if role=='employee' and not db.scalar(select(Ticket).where(Ticket.user_id==user.id)):
                db.add(Ticket(title=f'{name}: workstation access',description='Unable to access internal workstation.',priority='high',status='open',user_id=user.id))
        db.commit()
if __name__=='__main__': seed(); print('Local employee and agent accounts provisioned; passwords hashed.')
