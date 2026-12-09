from datetime import datetime, timezone, timedelta
HOURS = {'high':24, 'medium':48, 'low':72}
ACTIVE = ('open','in_progress')
def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)
def as_utc(value):
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
def deadline(created, priority):
    return as_utc(created) + timedelta(hours=HOURS[priority])
def is_overdue(created, priority, status, now):
    return status in ACTIVE and as_utc(now) > deadline(created, priority)
