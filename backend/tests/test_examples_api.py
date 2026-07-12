from fastapi.testclient import TestClient

from backend.app.main import create_app


def test_examples_return_three_fixed_cases_with_three_questions_each():
    response = TestClient(create_app()).get("/api/examples")

    assert response.status_code == 200
    assert [item["name"] for item in response.json()["items"]] == [
        "糖尿病",
        "高血压",
        "乳腺癌",
    ]
    assert all(len(item["questions"]) == 3 for item in response.json()["items"])