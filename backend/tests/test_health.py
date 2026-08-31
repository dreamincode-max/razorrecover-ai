from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "razorrecover-backend"
    assert "environment" in data
    assert "database_connected" in data
    assert "payment_provider" in data
    assert "ai_provider" in data
