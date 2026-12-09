import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"fs-api"))
from datetime import timedelta
from sqlalchemy import select
from sqlalchemy.orm import Session
from day10.db import engine, Ticket, User
from day13.sla import utcnow
from day12.seed import seed
seed()
with Session(engine) as db:
    user=db.scalar(select(User).where(User.email=='anita@example.test'))
    for title,priority,status,age in [('SLA: VPN interruption','high','open',30),('SLA: Access request','medium','in_progress',5),('SLA: Printer repair','low','resolved',100)]:
        if not db.scalar(select(Ticket).where(Ticket.title==title,Ticket.user_id==user.id)):
            db.add(Ticket(title=title,description='Training ticket for SLA acceptance testing.',priority=priority,status=status,user_id=user.id,created_at=utcnow()-timedelta(hours=age)))
    db.commit()
print('SLA acceptance-test tickets seeded.')
