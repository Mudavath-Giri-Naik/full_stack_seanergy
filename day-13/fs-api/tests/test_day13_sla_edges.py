"""Day 13 SLA edge cases: timestamp contract, boundary agreement, scope, filters and pagination."""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
import day10.api as api_module
import day13.sla as sla
from day10.db import Ticket
from test_day12 import scenario  # noqa: F401  (pytest fixture)

FRIDAY_NOON = datetime(2026, 12, 4, 12)  # naive UTC, as stored by SQLite


def freeze(monkeypatch, now):
    """Pin the server clock used by both the response model and the summary endpoint."""
    monkeypatch.setattr(sla, 'utcnow', lambda: now)
    monkeypatch.setattr(api_module, 'utcnow', lambda: now)


def parse(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def test_weekend_is_counted_in_calendar_hours():
    # FR1: low priority created Friday 12:00 UTC is due Monday 12:00 UTC (weekend included).
    due = sla.deadline(FRIDAY_NOON, 'low')
    assert due == datetime(2026, 12, 7, 12, tzinfo=timezone.utc)
    assert due.strftime('%A') == 'Monday'


def test_timestamps_are_explicit_utc(scenario):
    # Constitution 3 / FR1: every timestamp in the API carries a UTC offset so browsers
    # never reinterpret it in local time.
    c, h, _, _ = scenario
    body = c.get('/tickets/1', headers=h[1]).json()
    for key in ('created_at', 'due_at'):
        assert parse(body[key]).utcoffset() == timedelta(0), (key, body[key])
    assert parse(body['due_at']) - parse(body['created_at']) == timedelta(hours=24)


def test_summary_agrees_with_ticket_at_exact_boundary(scenario, monkeypatch):
    # FR2/FR3: at now == due_at the ticket is not overdue in either the detail or summary.
    c, h, engine, _ = scenario
    with Session(engine) as db:
        db.get(Ticket, 1).created_at = FRIDAY_NOON
        db.commit()
    freeze(monkeypatch, FRIDAY_NOON + timedelta(hours=24))
    assert c.get('/tickets/1', headers=h[1]).json()['overdue'] is False
    assert c.get('/tickets/sla-summary', headers=h[1]).json()['overdue'] == 0
    freeze(monkeypatch, FRIDAY_NOON + timedelta(hours=24, microseconds=1))
    assert c.get('/tickets/1', headers=h[1]).json()['overdue'] is True
    assert c.get('/tickets/sla-summary', headers=h[1]).json()['overdue'] == 1


def test_summary_independent_of_pagination_and_filters(scenario):
    # FR3: counts cover every role-visible ticket, not the current page or filter.
    c, h, engine, _ = scenario
    old = sla.utcnow() - timedelta(hours=100)
    with Session(engine) as db:
        for i, (priority, status) in enumerate(
            [('low', 'open'), ('medium', 'in_progress'), ('high', 'closed'), ('low', 'resolved'), ('medium', 'open')] * 3
        ):
            db.add(Ticket(title=f'Bulk {i}', description='Issue', priority=priority, status=status, user_id=1, created_at=old))
        db.commit()
    agent_summary = c.get('/tickets/sla-summary', headers=h[3]).json()
    employee_summary = c.get('/tickets/sla-summary', headers=h[1]).json()
    other_employee = c.get('/tickets/sla-summary', headers=h[2]).json()
    assert agent_summary == {'total': 17, 'active': 11, 'overdue': 9, 'completed': 6}
    assert employee_summary == {'total': 16, 'active': 10, 'overdue': 9, 'completed': 6}
    assert other_employee == {'total': 1, 'active': 1, 'overdue': 0, 'completed': 0}
    # The list honours filters and pagination; the summary does not change with them.
    page = c.get('/tickets?status=open&priority=low&limit=2&offset=0', headers=h[3]).json()
    assert page['total'] == 3 and len(page['items']) == 2
    assert all(t['status'] == 'open' and t['priority'] == 'low' and t['overdue'] for t in page['items'])
    # Every overdue flag on the full list sums to the summary count.
    items = c.get('/tickets?limit=100', headers=h[3]).json()['items']
    assert sum(t['overdue'] for t in items) == agent_summary['overdue']


def test_client_cannot_set_or_change_tracking_start(scenario):
    # FR5: created_at/due_at are server-owned on create and update.
    c, h, _, _ = scenario
    before = c.get('/tickets/1', headers=h[3]).json()
    after = c.patch('/tickets/1', headers=h[3], json={'created_at': '2000-01-01T00:00:00', 'due_at': '2000-01-02T00:00:00'}).json()
    assert after['created_at'] == before['created_at'] and after['due_at'] == before['due_at']


def test_employee_cannot_resolve_or_view_others(scenario):
    # Day 12 role rules stay intact for SLA fields.
    c, h, _, _ = scenario
    assert c.patch('/tickets/1', headers=h[1], json={'status': 'resolved'}).status_code == 403
    assert c.get('/tickets/2', headers=h[1]).status_code == 403
    assert [t['id'] for t in c.get('/tickets', headers=h[1]).json()['items']] == [1]
