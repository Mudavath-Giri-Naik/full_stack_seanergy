from datetime import datetime, timezone, timedelta
import pytest
from day13.sla import deadline, is_overdue, utcnow
from day10.db import Ticket
from sqlalchemy.orm import Session
from test_day12 import scenario
FRIDAY=datetime(2026,12,4,12,tzinfo=timezone.utc)
@pytest.mark.parametrize('priority,hours',[('high',24),('medium',48),('low',72)])
def test_deadline_weekend(priority,hours):
    assert deadline(FRIDAY,priority)==FRIDAY+timedelta(hours=hours)
@pytest.mark.parametrize('status,expected',[('open',True),('in_progress',True),('resolved',False),('closed',False)])
def test_overdue(status,expected):
    due=deadline(FRIDAY,'high')
    assert not is_overdue(FRIDAY,'high',status,due)
    assert is_overdue(FRIDAY,'high',status,due+timedelta(microseconds=1))==expected

def test_sla_api(scenario):
    c,h,engine,_=scenario
    with Session(engine) as db:
        db.get(Ticket,1).created_at=utcnow()-timedelta(hours=30)
        db.commit()
    assert c.get('/tickets/sla-summary').status_code==401
    assert c.get('/tickets/sla-summary',headers=h[1]).json()=={'total':1,'active':1,'overdue':1,'completed':0}
    assert c.get('/tickets/sla-summary',headers=h[3]).json()=={'total':2,'active':2,'overdue':1,'completed':0}
    assert c.get('/tickets?limit=1',headers=h[3]).json()['total']==2
    first=c.get('/tickets/1',headers=h[1]).json(); assert first['overdue']
    assert c.get('/tickets/1',headers=h[2]).status_code==403
    changed=c.patch('/tickets/1',headers=h[3],json={'priority':'low'}).json()
    assert changed['created_at']==first['created_at'] and not changed['overdue']
    c.patch('/tickets/1',headers=h[3],json={'priority':'high','status':'resolved'})
    assert c.get('/tickets/sla-summary',headers=h[3]).json()=={'total':2,'active':1,'overdue':0,'completed':1}
    assert c.patch('/tickets/1',headers=h[3],json={'status':'open'}).json()['overdue']
    fresh=c.post('/tickets',headers=h[1],json={'title':'New','description':'Issue','priority':'medium','user_id':1,'created_at':'2000-01-01T00:00:00'}).json()
    assert not fresh['overdue'] and fresh['created_at'][:4]!='2000'
