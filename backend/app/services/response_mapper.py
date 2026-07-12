from types import MappingProxyType


QUESTION_TYPE_LABELS = MappingProxyType({
    "disease_symptom": "疾病症状",
    "symptom_disease": "症状相关疾病",
    "disease_cause": "疾病病因",
    "disease_acompany": "并发疾病",
    "disease_not_food": "饮食禁忌",
    "disease_do_food": "推荐饮食",
    "food_not_disease": "食物禁忌疾病",
    "food_do_disease": "食物适宜疾病",
    "disease_drug": "疾病用药",
    "drug_disease": "药品相关疾病",
    "disease_check": "疾病检查",
    "check_disease": "检查相关疾病",
    "disease_prevent": "疾病预防",
    "disease_lasttime": "治疗周期",
    "disease_cureway": "治疗方式",
    "disease_cureprob": "治愈概率",
    "disease_easyget": "易感人群",
    "disease_desc": "疾病简介",
})

CLASSIFIER_ENTITY_TYPES = MappingProxyType({
    "disease": "Disease",
    "symptom": "Symptom",
    "check": "Check",
    "drug": "Drug",
    "food": "Food",
    "department": "Department",
    "producer": "Producer",
})

RELATION_SPECS = MappingProxyType({
    "disease_symptom": ("has_symptom", "Disease", "Symptom"),
    "symptom_disease": ("has_symptom", "Disease", "Symptom"),
    "disease_acompany": ("acompany_with", "Disease", "Disease"),
    "disease_not_food": ("no_eat", "Disease", "Food"),
    "disease_do_food": ("do_eat", "Disease", "Food"),
    "food_not_disease": ("no_eat", "Disease", "Food"),
    "food_do_disease": ("do_eat", "Disease", "Food"),
    "disease_drug": ("common_drug", "Disease", "Drug"),
    "drug_disease": ("common_drug", "Disease", "Drug"),
    "disease_check": ("need_check", "Disease", "Check"),
    "check_disease": ("need_check", "Disease", "Check"),
})

RELATION_TYPES_BY_NAME = MappingProxyType({
    "症状": "has_symptom",
    "疾病症状": "has_symptom",
    "诊断检查": "need_check",
    "所需检查": "need_check",
    "常用药品": "common_drug",
    "好评药品": "recommand_drug",
    "推荐药品": "recommand_drug",
    "宜吃": "do_eat",
    "忌吃": "no_eat",
    "推荐食谱": "recommand_eat",
    "所属科室": "belongs_to",
    "属于": "belongs_to",
    "并发症": "acompany_with",
    "并发疾病": "acompany_with",
    "生产药品": "drugs_of",
    "在售药品": "drugs_of",
})

PROPERTY_QUESTION_TYPES = frozenset({
    "disease_cause",
    "disease_prevent",
    "disease_lasttime",
    "disease_cureway",
    "disease_cureprob",
    "disease_easyget",
    "disease_desc",
})


class ResponseMapper:
    def map_answer(self, entities, groups, suggested_questions):
        nodes = {}
        edges = {}
        evidence_paths = []
        entity_refs = self._entity_refs(entities)

        for entity in entity_refs:
            nodes[entity["id"]] = {
                "id": entity["id"],
                "name": entity["name"],
                "type": entity["type"],
                "properties": {},
            }

        for group in groups:
            question_type = group["question_type"]
            for record in group.get("records", []):
                if question_type in RELATION_SPECS:
                    self._map_relationship_record(
                        nodes,
                        edges,
                        evidence_paths,
                        question_type,
                        record,
                    )
                elif question_type in PROPERTY_QUESTION_TYPES:
                    self._map_property_record(
                        nodes,
                        evidence_paths,
                        question_type,
                        record,
                    )

        first_entity_id = entity_refs[0]["id"] if entity_refs else None
        answers = [group["answer"] for group in groups if group.get("answer")]
        primary_type = groups[0]["question_type"] if groups else None
        return {
            "resultStatus": "success",
            "answer": "\n".join(answers),
            "questionType": primary_type,
            "questionTypeLabel": QUESTION_TYPE_LABELS.get(primary_type),
            "entities": entity_refs,
            "graph": {
                "centerId": first_entity_id,
                "nodes": list(nodes.values()),
                "edges": list(edges.values()),
                "truncated": False,
                "totalNodes": len(nodes),
                "totalEdges": len(edges),
            },
            "evidencePaths": evidence_paths,
            "suggestedQuestions": list(suggested_questions),
        }

    def _map_relationship_record(
        self,
        nodes,
        edges,
        evidence_paths,
        question_type,
        record,
    ):
        source_name = record.get("m.name")
        target_name = record.get("n.name")
        if not source_name or not target_name:
            return

        default_relation_type, source_type, target_type = RELATION_SPECS[question_type]
        relation_type = RELATION_TYPES_BY_NAME.get(
            record.get("r.name"),
            default_relation_type,
        )
        source_id = f"{source_type}:{source_name}"
        target_id = f"{target_type}:{target_name}"
        nodes[source_id] = {
            "id": source_id,
            "name": source_name,
            "type": source_type,
            "properties": {},
        }
        nodes[target_id] = {
            "id": target_id,
            "name": target_name,
            "type": target_type,
            "properties": {},
        }

        relation_label = record.get("r.name") or QUESTION_TYPE_LABELS[
            question_type
        ]
        edge_id = f"{source_id}|{relation_type}|{target_id}"
        edges[edge_id] = {
            "id": edge_id,
            "source": source_id,
            "target": target_id,
            "type": relation_type,
            "label": relation_label,
        }
        self._append_path(
            evidence_paths,
            [source_id, target_id],
            [edge_id],
            f"{source_name} → {relation_label} → {target_name}",
        )

    def _map_property_record(
        self,
        nodes,
        evidence_paths,
        question_type,
        record,
    ):
        name = record.get("m.name")
        if not name:
            return

        node_id = f"Disease:{name}"
        nodes[node_id] = {
            "id": node_id,
            "name": name,
            "type": "Disease",
            "properties": {},
        }
        self._append_path(
            evidence_paths,
            [node_id],
            [],
            f"{name} → {QUESTION_TYPE_LABELS[question_type]}",
        )

    @staticmethod
    def _append_path(evidence_paths, node_ids, edge_ids, label):
        path = {
            "nodeIds": node_ids,
            "edgeIds": edge_ids,
            "label": label,
        }
        if path not in evidence_paths:
            evidence_paths.append(path)

    @staticmethod
    def _entity_refs(entities):
        refs = []
        for name, entity_types in entities.items():
            for entity_type in entity_types:
                graph_type = CLASSIFIER_ENTITY_TYPES.get(entity_type)
                if graph_type is None:
                    continue
                refs.append({
                    "id": f"{graph_type}:{name}",
                    "name": name,
                    "type": graph_type,
                })
        return refs