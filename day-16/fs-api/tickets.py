from __future__ import annotations
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Protocol

class Status(StrEnum):
    OPEN = 'open'
    IN_PROGRESS = 'in_progress'
    RESOLVED = 'resolved'
    CLOSED = 'closed'

class TicketError(Exception):
    pass

@dataclass(frozen=True)
class Ticket:
    id: int
    title: str
    priority: str
    status: Status = Status.OPEN

class Repository(Protocol):
    def put(self, ticket: Ticket) -> None: ...
    def get(self, ticket_id: int) -> Ticket: ...
    def all(self) -> list[Ticket]: ...

class MemoryRepository:
    def __init__(self) -> None:
        self._data: dict[int, Ticket] = {}
    def put(self, ticket: Ticket) -> None:
        self._data[ticket.id] = ticket
    def get(self, ticket_id: int) -> Ticket:
        try:
            return self._data[ticket_id]
        except KeyError as exc:
            raise TicketError('Ticket not found') from exc
    def all(self) -> list[Ticket]:
        return list(self._data.values())

TRANSITIONS = {Status.OPEN: {Status.IN_PROGRESS},
               Status.IN_PROGRESS: {Status.RESOLVED},
               Status.RESOLVED: {Status.CLOSED}, Status.CLOSED: set()}

class TicketService:
    def __init__(self, repo: Repository) -> None:
        self.repo = repo
    def create(self, title: str, priority: str) -> Ticket:
        if not title.strip():
            raise TicketError('Title required')
        if priority not in {'low', 'medium', 'high'}:
            raise TicketError('Invalid priority')
        ticket = Ticket(max((t.id for t in self.repo.all()), default=0)+1,
                        title.strip(), priority)
        self.repo.put(ticket)
        return ticket
    def list(self) -> list[Ticket]:
        return self.repo.all()
    def filter(self, status: Status | None = None,
               priority: str | None = None) -> list[Ticket]:
        return [t for t in self.list() if (status is None or t.status == status)
                and (priority is None or t.priority == priority)]
    def update_status(self, ticket_id: int, status: Status) -> Ticket:
        ticket = self.repo.get(ticket_id)
        if status not in TRANSITIONS[ticket.status]:
            raise TicketError('Invalid status transition')
        updated = replace(ticket, status=status)
        self.repo.put(updated)
        return updated
