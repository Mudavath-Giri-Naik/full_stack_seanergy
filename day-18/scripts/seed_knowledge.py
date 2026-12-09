import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fs-api'))
from sqlalchemy import select
from sqlalchemy.orm import Session
from day10.db import engine,Ticket,User
from day12.seed import seed
seed()
CORPUS = [('VPN disconnect', 'VPN tunnel drops repeatedly; update VPN client and reset network adapter', 'network', 'VPN connection drops every few minutes'), ('Laptop battery', 'Battery drains quickly; replace worn battery and update power drivers', 'hardware', 'Laptop loses charge very fast'), ('Password reset', 'Account password expired; reset password through identity portal', 'access', 'Cannot sign in because password expired'), ('Printer jam', 'Printer paper jam; remove stuck sheet and clean rollers', 'hardware', 'Paper stuck inside printer'), ('Email sync', 'Outlook email not syncing; rebuild mail profile', 'software', 'Outlook stopped receiving mail'), ('Wi-Fi access', 'Wireless connection fails; forget network and reconnect', 'network', 'Cannot connect to wireless Wi-Fi'), ('Software install', 'Application install blocked; request approved package from software center', 'software', 'Need permission to install application'), ('MFA device', 'Lost MFA phone; enroll replacement authenticator after verification', 'access', 'Lost phone cannot authenticate'), ('Disk space', 'Disk full; remove temporary files and archive old data', 'hardware', 'Storage full on computer'), ('Monitor blank', 'External monitor blank; reconnect HDMI cable and select correct input', 'hardware', 'Second screen shows no picture')]
with Session(engine) as db:
    user=db.scalar(select(User).where(User.email=='anita@example.test'))
    for title,desc,cat,_ in CORPUS:
        if not db.scalar(select(Ticket).where(Ticket.title==title,Ticket.user_id==user.id)):
            db.add(Ticket(title=title,description=desc,category=cat,priority='medium',status='resolved',user_id=user.id))
    db.commit()
print('Resolved knowledge corpus seeded.')
