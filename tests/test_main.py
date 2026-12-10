
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home():

    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "AI DevOps Monitoring System is running successfully with Docker and GitHub!"
    }


def test_health():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "Healthy"


def test_system_metrics():

    response = client.get("/system")

    assert response.status_code == 200

    data = response.json()

    assert "hostname" in data

    assert "cpu_usage_percent" in data

    assert "memory_usage_percent" in data

    assert "disk_usage_percent" in data


def test_invalid_endpoint():

    response = client.get("/invalid")

    assert response.status_code == 404
