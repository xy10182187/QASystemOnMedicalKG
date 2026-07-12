from fastapi.testclient import TestClient

from backend.app.main import create_app


class HealthyService:
    def status(self):
        return {"status": "ok", "neo4j": "connected", "classifier": "ready"}


def test_health_returns_dependency_status():
    app = create_app(health_service=HealthyService())
    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "neo4j": "connected",
        "classifier": "ready",
    }