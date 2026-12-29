
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "active"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_information():
    response = client.get("/api/v1")

    assert response.status_code == 200
    assert "modules" in response.json()
    assert len(response.json()["modules"]) == 8
