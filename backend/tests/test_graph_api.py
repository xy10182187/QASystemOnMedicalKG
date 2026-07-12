from fastapi.testclient import TestClient

from backend.app.main import create_app


class FakeGraphService:
    def get_neighborhood(self, entity_id, relation_types, limit):
        assert entity_id == "Disease:糖尿病"
        assert relation_types == ["has_symptom"]
        assert limit == 50
        return {
            "centerId": "Disease:糖尿病",
            "nodes": [{
                "id": "Disease:糖尿病",
                "name": "糖尿病",
                "type": "Disease",
                "properties": {},
            }],
            "edges": [],
            "truncated": False,
            "totalNodes": 1,
            "totalEdges": 0,
        }


def test_graph_endpoint_decodes_entity_id_and_filters_relations():
    app = create_app(graph_service=FakeGraphService())
    response = TestClient(app).get(
        "/api/graph/Disease%3A糖尿病",
        params={"relationTypes": "has_symptom"},
    )

    assert response.status_code == 200
    assert response.json()["nodes"][0]["id"] == "Disease:糖尿病"


def test_graph_endpoint_rejects_unknown_relation_type():
    app = create_app(graph_service=FakeGraphService())
    response = TestClient(app).get(
        "/api/graph/Disease%3A糖尿病",
        params={"relationTypes": "unsafe_relation"},
    )

    assert response.status_code == 400