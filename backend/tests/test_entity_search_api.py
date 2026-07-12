from fastapi.testclient import TestClient

from backend.app.main import create_app


class FakeGraphService:
    def search_entities(self, query, limit):
        assert query == "糖尿"
        assert limit == 10
        return [{
            "id": "Disease:糖尿病",
            "name": "糖尿病",
            "type": "Disease",
            "typeLabel": "疾病",
        }]


def test_search_entities_returns_matches():
    app = create_app(graph_service=FakeGraphService())
    response = TestClient(app).get(
        "/api/entities/search",
        params={"q": "糖尿"},
    )

    assert response.status_code == 200
    assert response.json()["items"][0]["name"] == "糖尿病"


def test_search_entities_rejects_blank_query():
    app = create_app(graph_service=FakeGraphService())

    response = TestClient(app).get(
        "/api/entities/search",
        params={"q": "   "},
    )

    assert response.status_code == 422