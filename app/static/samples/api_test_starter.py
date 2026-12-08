"""Starter FastAPI TestClient checks (CORE-301)."""
from fastapi.testclient import TestClient
from campus_grievance_api import app

client = TestClient(app)


def test_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
