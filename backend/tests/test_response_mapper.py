from backend.app.services.response_mapper import ResponseMapper


def test_maps_symptom_records_to_graph_and_evidence_path():
    mapper = ResponseMapper()
    groups = [{
        "question_type": "disease_symptom",
        "answer": "糖尿病的症状包括：多饮",
        "records": [{
            "m.name": "糖尿病",
            "r.name": "疾病症状",
            "n.name": "多饮",
        }],
    }]

    response = mapper.map_answer(
        entities={"糖尿病": ["disease"]},
        groups=groups,
        suggested_questions=[],
    )

    assert response["graph"]["nodes"][0]["id"] == "Disease:糖尿病"
    assert response["graph"]["edges"][0]["type"] == "has_symptom"
    assert response["evidencePaths"][0]["label"] == "糖尿病 → 疾病症状 → 多饮"


def test_maps_property_records_without_fabricating_edges():
    mapper = ResponseMapper()
    groups = [{
        "question_type": "disease_cause",
        "answer": "糖尿病的病因包括：遗传因素",
        "records": [{"m.name": "糖尿病", "m.cause": "遗传因素"}],
    }]

    response = mapper.map_answer(
        entities={"糖尿病": ["disease"]},
        groups=groups,
        suggested_questions=[],
    )

    assert response["graph"]["edges"] == []
    assert response["evidencePaths"][0]["label"] == "糖尿病 → 疾病病因"

def test_maps_recommended_food_to_its_actual_relation_type():
    mapper = ResponseMapper()
    groups = [{
        "question_type": "disease_do_food",
        "answer": "糖尿病推荐食谱：燕麦",
        "records": [{
            "m.name": "糖尿病",
            "r.name": "推荐食谱",
            "n.name": "燕麦",
        }],
    }]

    response = mapper.map_answer(
        entities={"糖尿病": ["disease"]},
        groups=groups,
        suggested_questions=[],
    )

    assert response["graph"]["edges"][0]["type"] == "recommand_eat"
