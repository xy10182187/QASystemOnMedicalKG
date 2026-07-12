from answer_search import AnswerSearcher
from question_classifier import QuestionClassifier
from question_parser import QuestionPaser

from .examples import DEFAULT_SUGGESTED_QUESTIONS
from .response_mapper import ResponseMapper


UNRECOGNIZED_ANSWER = (
    "暂未识别到医疗实体。请尝试从糖尿病、高血压或乳腺癌开始提问。"
)
NO_RESULT_ANSWER = "暂未在当前知识图谱中找到对应信息。"


class QAService:
    def __init__(
        self,
        classifier=None,
        parser=None,
        searcher=None,
        mapper=None,
    ):
        self.classifier = classifier
        self.parser = parser
        self.searcher = searcher
        self.mapper = mapper or ResponseMapper()

    def ask(self, question):
        normalized_question = question.strip()
        if not normalized_question:
            return self._empty_result(
                "unrecognized",
                UNRECOGNIZED_ANSWER,
            )

        classifier = self._get_classifier()
        classification = classifier.classify(normalized_question)
        if not classification or not classification.get("args"):
            return self._empty_result(
                "unrecognized",
                UNRECOGNIZED_ANSWER,
            )

        sql_groups = self._get_parser().parser_main(classification)
        if not sql_groups:
            return self._empty_result("no_result", NO_RESULT_ANSWER)

        groups = self._get_searcher().search_main(sql_groups)
        if not groups:
            return self._empty_result("no_result", NO_RESULT_ANSWER)

        return self.mapper.map_answer(
            entities=classification["args"],
            groups=groups,
            suggested_questions=DEFAULT_SUGGESTED_QUESTIONS,
        )

    def _get_classifier(self):
        if self.classifier is None:
            self.classifier = QuestionClassifier()
        return self.classifier

    def _get_parser(self):
        if self.parser is None:
            self.parser = QuestionPaser()
        return self.parser

    def _get_searcher(self):
        if self.searcher is None:
            self.searcher = AnswerSearcher()
        return self.searcher

    @staticmethod
    def _empty_graph():
        return {
            "centerId": None,
            "nodes": [],
            "edges": [],
            "truncated": False,
            "totalNodes": 0,
            "totalEdges": 0,
        }

    def _empty_result(self, result_status, answer):
        return {
            "resultStatus": result_status,
            "answer": answer,
            "questionType": None,
            "questionTypeLabel": None,
            "entities": [],
            "graph": self._empty_graph(),
            "evidencePaths": [],
            "suggestedQuestions": list(DEFAULT_SUGGESTED_QUESTIONS),
        }