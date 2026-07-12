from backend.app.services.qa_service import QAService


class FakeClassifier:
    def __init__(self, result):
        self.result = result

    def classify(self, question):
        return self.result


class FakeParser:
    def parser_main(self, classification):
        return [{"question_type": "disease_symptom", "sql": []}]


class FakeSearcher:
    def __init__(self, groups):
        self.groups = groups

    def search_main(self, groups):
        return self.groups


class FakeMapper:
    def map_answer(self, entities, groups, suggested_questions):
        return {
            "resultStatus": "success",
            "answer": groups[0]["answer"],
            "questionType": groups[0]["question_type"],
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
            "suggestedQuestions": list(suggested_questions),
        }


def test_qa_returns_unrecognized_without_entities():
    service = QAService(
        classifier=FakeClassifier({}),
        parser=FakeParser(),
        searcher=FakeSearcher([]),
        mapper=FakeMapper(),
    )

    result = service.ask("随便问问")

    assert result["resultStatus"] == "unrecognized"
    assert result["graph"]["nodes"] == []


def test_qa_returns_no_result_for_empty_search_groups():
    service = QAService(
        classifier=FakeClassifier({
            "args": {"糖尿病": ["disease"]},
            "question_types": ["disease_symptom"],
        }),
        parser=FakeParser(),
        searcher=FakeSearcher([]),
        mapper=FakeMapper(),
    )

    result = service.ask("糖尿病有哪些症状？")

    assert result["resultStatus"] == "no_result"
    assert result["graph"]["edges"] == []