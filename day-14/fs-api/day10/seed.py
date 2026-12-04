from sqlalchemy import select
from sqlalchemy.orm import Session
from day10.db import engine, User, Ticket, Comment
with Session(engine) as s:
    if s.scalar(select(User).where(User.email=='anita@example.test')) is None:
        u=User(name='Anita Rao',email='anita@example.test'); v=User(name='Ravi Kumar',email='ravi@example.test'); s.add_all([u,v]); s.flush()
        records=[Ticket(title='VPN connection fails',description='VPN disconnects after sign-in',priority='high',status='open',user_id=u.id),Ticket(title='Request IDE license',description='Need IDE access for development',priority='medium',status='in_progress',user_id=v.id),Ticket(title='Mouse replacement',description='Scroll wheel not responding',priority='low',status='resolved',user_id=u.id),Ticket(title='Build pipeline timeout',description='CI build exceeds time limit',priority='high',status='open',user_id=v.id)]
        s.add_all(records); s.flush(); s.add(Comment(ticket_id=records[0].id,user_id=v.id,body='Checking VPN gateway logs.')); s.commit()
    for ticket,user in s.execute(select(Ticket,User).join(Ticket.user).order_by(Ticket.id)):
        print(f'{ticket.id}: {ticket.title} | {ticket.priority} | {ticket.status} | {user.name}')
