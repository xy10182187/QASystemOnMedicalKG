#!/usr/bin/env python3
# coding: utf-8
# File: question_parser.py
# Author: lhy<lhy_in_blcu@126.com,https://huangyong.github.io>
# Date: 18-10-4

class QuestionPaser:

    '''构建实体节点'''
    def build_entitydict(self, args):
        entity_dict = {}
        for arg, types in args.items():
            for type in types:
                if type not in entity_dict:
                    entity_dict[type] = [arg]
                else:
                    entity_dict[type].append(arg)

        return entity_dict

    '''解析主函数'''
    def parser_main(self, res_classify):
        args = res_classify['args']
        entity_dict = self.build_entitydict(args)
        question_types = res_classify['question_types']
        sqls = []
        for question_type in question_types:
            sql_ = {}
            sql_['question_type'] = question_type
            sql = []
            if question_type == 'disease_symptom':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'symptom_disease':
                sql = self.sql_transfer(question_type, entity_dict.get('symptom'))

            elif question_type == 'disease_cause':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_acompany':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_not_food':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_do_food':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'food_not_disease':
                sql = self.sql_transfer(question_type, entity_dict.get('food'))

            elif question_type == 'food_do_disease':
                sql = self.sql_transfer(question_type, entity_dict.get('food'))

            elif question_type == 'disease_drug':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'drug_disease':
                sql = self.sql_transfer(question_type, entity_dict.get('drug'))

            elif question_type == 'disease_check':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'check_disease':
                sql = self.sql_transfer(question_type, entity_dict.get('check'))

            elif question_type == 'disease_prevent':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_lasttime':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_cureway':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_cureprob':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_easyget':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            elif question_type == 'disease_desc':
                sql = self.sql_transfer(question_type, entity_dict.get('disease'))

            if sql:
                sql_['sql'] = sql

                sqls.append(sql_)

        return sqls

    '''针对不同的问题，分开进行处理'''
    def sql_transfer(self, question_type, entities):
        if not entities:
            return []

        def query(cypher, entity):
            return {
                "cypher": cypher,
                "parameters": {"entity": entity},
            }

        query_templates = {
            "disease_cause": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.cause",
            ),
            "disease_prevent": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.prevent",
            ),
            "disease_lasttime": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.cure_lasttime",
            ),
            "disease_cureprob": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.cured_prob",
            ),
            "disease_cureway": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.cure_way",
            ),
            "disease_easyget": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.easy_get",
            ),
            "disease_desc": (
                "MATCH (m:Disease) where m.name = $entity return m.name, m.desc",
            ),
            "disease_symptom": (
                "MATCH (m:Disease)-[r:has_symptom]->(n:Symptom) where m.name = $entity return m.name, r.name, n.name",
            ),
            "symptom_disease": (
                "MATCH (m:Disease)-[r:has_symptom]->(n:Symptom) where n.name = $entity return m.name, r.name, n.name",
            ),
            "disease_acompany": (
                "MATCH (m:Disease)-[r:acompany_with]->(n:Disease) where m.name = $entity return m.name, r.name, n.name",
                "MATCH (m:Disease)-[r:acompany_with]->(n:Disease) where n.name = $entity return m.name, r.name, n.name",
            ),
            "disease_not_food": (
                "MATCH (m:Disease)-[r:no_eat]->(n:Food) where m.name = $entity return m.name, r.name, n.name",
            ),
            "disease_do_food": (
                "MATCH (m:Disease)-[r:do_eat]->(n:Food) where m.name = $entity return m.name, r.name, n.name",
                "MATCH (m:Disease)-[r:recommand_eat]->(n:Food) where m.name = $entity return m.name, r.name, n.name",
            ),
            "food_not_disease": (
                "MATCH (m:Disease)-[r:no_eat]->(n:Food) where n.name = $entity return m.name, r.name, n.name",
            ),
            "food_do_disease": (
                "MATCH (m:Disease)-[r:do_eat]->(n:Food) where n.name = $entity return m.name, r.name, n.name",
                "MATCH (m:Disease)-[r:recommand_eat]->(n:Food) where n.name = $entity return m.name, r.name, n.name",
            ),
            "disease_drug": (
                "MATCH (m:Disease)-[r:common_drug]->(n:Drug) where m.name = $entity return m.name, r.name, n.name",
                "MATCH (m:Disease)-[r:recommand_drug]->(n:Drug) where m.name = $entity return m.name, r.name, n.name",
            ),
            "drug_disease": (
                "MATCH (m:Disease)-[r:common_drug]->(n:Drug) where n.name = $entity return m.name, r.name, n.name",
                "MATCH (m:Disease)-[r:recommand_drug]->(n:Drug) where n.name = $entity return m.name, r.name, n.name",
            ),
            "disease_check": (
                "MATCH (m:Disease)-[r:need_check]->(n:Check) where m.name = $entity return m.name, r.name, n.name",
            ),
            "check_disease": (
                "MATCH (m:Disease)-[r:need_check]->(n:Check) where n.name = $entity return m.name, r.name, n.name",
            ),
        }

        templates = query_templates.get(question_type)
        if templates is None:
            return []

        return [
            query(cypher, entity)
            for cypher in templates
            for entity in entities
        ]

if __name__ == '__main__':
    handler = QuestionPaser()
