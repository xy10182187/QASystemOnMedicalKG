import os
import unittest
from unittest.mock import patch

from answer_search import AnswerSearcher


class FakeCursor:
    def __init__(self, records):
        self.records = records

    def data(self):
        return self.records


class FakeGraph:
    def __init__(self, records):
        self.records = records
        self.calls = []

    def __bool__(self):
        return False

    def run(self, cypher, parameters=None):
        self.calls.append((cypher, parameters))
        return FakeCursor(self.records)


class AnswerSearcherTests(unittest.TestCase):
    @patch("answer_search.Graph")
    def test_injected_falsey_graph_does_not_create_connection(self, graph_factory):
        fake = FakeGraph([])

        searcher = AnswerSearcher(graph=fake)

        self.assertIs(searcher.g, fake)
        graph_factory.assert_not_called()

    def test_search_main_passes_parameters_and_returns_structured_group(self):
        records = [{"m.name": "糖尿病", "n.name": "多饮"}]
        fake = FakeGraph(records)
        searcher = AnswerSearcher(graph=fake)
        query = {
            "cypher": (
                "MATCH (m:Disease)-[r:has_symptom]->(n:Symptom) "
                "where m.name = $entity return m.name, r.name, n.name"
            ),
            "parameters": {"entity": "糖尿病"},
        }

        result = searcher.search_main(
            [{"question_type": "disease_symptom", "sql": [query]}]
        )

        self.assertEqual(fake.calls, [(query["cypher"], query["parameters"])])
        self.assertEqual(
            result,
            [
                {
                    "question_type": "disease_symptom",
                    "answer": searcher.answer_prettify(
                        "disease_symptom", records
                    ),
                    "records": records,
                }
            ],
        )

    def test_search_main_skips_group_without_answer(self):
        fake = FakeGraph([])
        searcher = AnswerSearcher(graph=fake)

        result = searcher.search_main(
            [
                {
                    "question_type": "disease_symptom",
                    "sql": [
                        {
                            "cypher": "MATCH (m:Disease) where m.name = $entity",
                            "parameters": {"entity": "糖尿病"},
                        }
                    ],
                }
            ]
        )

        self.assertEqual(result, [])

    @patch("answer_search.Graph")
    def test_default_graph_connection_uses_environment(self, graph_factory):
        environment = {
            "NEO4J_URI": "http://neo4j.example:7474",
            "NEO4J_USER": "medical-user",
            "NEO4J_PASSWORD": "secret",
        }

        with patch.dict(os.environ, environment, clear=False):
            AnswerSearcher()

        graph_factory.assert_called_once_with(
            environment["NEO4J_URI"],
            auth=(environment["NEO4J_USER"], environment["NEO4J_PASSWORD"]),
        )


if __name__ == "__main__":
    unittest.main()
