import unittest

from question_parser import QuestionPaser


class QuestionParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = QuestionPaser()

    def test_disease_symptom_uses_parameterized_entity(self):
        result = self.parser.sql_transfer("disease_symptom", ["糖尿病"])

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0],
            {
                "cypher": (
                    "MATCH (m:Disease)-[r:has_symptom]->(n:Symptom) "
                    "where m.name = $entity return m.name, r.name, n.name"
                ),
                "parameters": {"entity": "糖尿病"},
            },
        )
        self.assertIn("m.name = $entity", result[0]["cypher"])
        self.assertNotIn("糖尿病", result[0]["cypher"])

    def test_unknown_question_type_returns_empty_list(self):
        self.assertEqual(self.parser.sql_transfer("unknown", ["糖尿病"]), [])


    def test_all_known_question_types_keep_entities_out_of_cypher(self):
        question_types = [
            "disease_cause",
            "disease_prevent",
            "disease_lasttime",
            "disease_cureprob",
            "disease_cureway",
            "disease_easyget",
            "disease_desc",
            "disease_symptom",
            "symptom_disease",
            "disease_acompany",
            "disease_not_food",
            "disease_do_food",
            "food_not_disease",
            "food_do_disease",
            "disease_drug",
            "drug_disease",
            "disease_check",
            "check_disease",
        ]
        entity = "entity' OR 1=1"

        for question_type in question_types:
            with self.subTest(question_type=question_type):
                queries = self.parser.sql_transfer(question_type, [entity])
                self.assertTrue(queries)
                for query in queries:
                    self.assertNotIn(entity, query["cypher"])
                    self.assertEqual(query["parameters"], {"entity": entity})

if __name__ == "__main__":
    unittest.main()
