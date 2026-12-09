from fastapi.testclient import TestClient
from diagnostic import app, ITEMS

def test_items() -> None:
    response = TestClient(app).get('/items')
    assert response.status_code == 200
    assert response.json() == ITEMS
