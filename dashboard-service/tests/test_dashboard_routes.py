from fastapi.testclient import TestClient
from src.main import dashboard_app

client = TestClient(dashboard_app)

def test_get_violations_table():
    response = client.get("/dashboard/violations/table?page=1&size=50")
    assert response.status_code == 200
    data = response.json()
    assert "violations" in data
    assert "total" in data

def test_get_violation_trends():
    response = client.get("/dashboard/violations/trends?days=30")
    assert response.status_code == 200
    data = response.json()
    assert "trends" in data
