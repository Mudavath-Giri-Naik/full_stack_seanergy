import pytest
from tickets import MemoryRepository, Status, TicketError, TicketService

@pytest.fixture
def service() -> TicketService:
    return TicketService(MemoryRepository())

def test_create(service):
    assert service.create(' Laptop ', 'high').title == 'Laptop'
def test_list(service):
    a = service.create('A', 'low'); b = service.create('B', 'high')
    assert service.list() == [a,b] and a.id != b.id
def test_filter_priority(service):
    a = service.create('A', 'low'); service.create('B', 'high')
    assert service.filter(priority='low') == [a]
def test_filter_status(service):
    a = service.create('A', 'low'); service.create('B','high')
    updated = service.update_status(a.id, Status.IN_PROGRESS)
    assert service.filter(Status.IN_PROGRESS, 'low') == [updated]
def test_valid_transitions(service):
    a = service.create('A','low')
    for status in (Status.IN_PROGRESS, Status.RESOLVED, Status.CLOSED):
        assert service.update_status(a.id,status).status == status
def test_invalid_skip(service):
    a = service.create('A','low')
    with pytest.raises(TicketError): service.update_status(a.id,Status.CLOSED)
    assert service.list() == [a]
def test_invalid_reverse(service):
    a = service.create('A','low'); service.update_status(a.id,Status.IN_PROGRESS)
    with pytest.raises(TicketError): service.update_status(a.id,Status.OPEN)
def test_missing_ticket(service):
    with pytest.raises(TicketError): service.update_status(99,Status.RESOLVED)
def test_blank_title(service):
    with pytest.raises(TicketError): service.create(' ','high')
def test_invalid_priority(service):
    with pytest.raises(TicketError): service.create('A','urgent')
