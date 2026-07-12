from fastapi.testclient import TestClient

from backend.app.main import create_app


class FakeQAService:
    def ask(self, question):
        assert question == "糖尿病有哪些症状？"
        return {
            "resultStatus": "success",
            "answer": "糖尿病的症状包括：多饮",
            "questionType": "disease_symptom",
            "questionTypeLabel": "疾病症状",
            "entities": [],
            "graph": {
                "centerId": None,
                "nodes": [],
                "edges": [],
                "truncated": False,
                "totalNodes": 0,
                "totalEdges": 0,
            },
            "evidencePaths": [],
            "suggestedQuestions": ["糖尿病需要做什么检查？"],
        }


def test_qa_returns_structured_answer():
    app = create_app(qa_service=FakeQAService())
    response = TestClient(app).post(
        "/api/qa",
        json={"question": "糖尿病有哪些症状？"},
    )

    assert response.status_code == 200
    assert response.json()["questionType"] == "disease_symptom"


def test_qa_rejects_blank_question():
    app = create_app(qa_service=FakeQAService())
    response = TestClient(app).post("/api/qa", json={"question": ""})

    assert response.status_code == 422
from py2neo.errors import ServiceUnavailable


class UnavailableQAService:
    def ask(self, question):
        raise ServiceUnavailable("password=secret")


def test_qa_hides_neo4j_error_details():
    app = create_app(qa_service=UnavailableQAService())
    response = TestClient(app).post(
        "/api/qa",
        json={"question": "糖尿病有哪些症状？"},
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": {
            "code": "neo4j_unavailable",
            "message": "知识图谱服务暂不可用",
        }
    }
