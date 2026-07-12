import unittest
from unittest.mock import patch

from answer_search import AnswerSearcher
from build_medicalgraph import MedicalGraph
from question_classifier import QuestionClassifier


class RuntimeCompatibilityTests(unittest.TestCase):
    @patch('answer_search.Graph')
    def test_application_components_initialize(self, graph):
        classifier = QuestionClassifier()
        searcher = AnswerSearcher()

        self.assertIsNotNone(classifier.region_tree)
        self.assertEqual(searcher.num_limit, 20)
        graph.assert_called_once()

    @patch('build_medicalgraph.Graph')
    def test_graph_data_is_opened_as_utf8(self, _graph):
        captured = {}

        class StopReading(Exception):
            pass

        def fake_open(*args, **kwargs):
            captured.update(kwargs)
            raise StopReading()

        graph = MedicalGraph()
        with patch('builtins.open', fake_open):
            with self.assertRaises(StopReading):
                graph.read_nodes()

        self.assertEqual(captured.get('encoding'), 'utf-8')


if __name__ == "__main__":
    unittest.main()