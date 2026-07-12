from collections.abc import Callable
from types import MappingProxyType
from urllib.parse import unquote

from py2neo import Graph


ENTITY_LABELS = MappingProxyType({
    "Disease": "疾病",
    "Symptom": "症状",
    "Check": "检查",
    "Drug": "药品",
    "Food": "食物",
    "Department": "科室",
    "Producer": "药品生产信息",
})

RELATION_LABELS = MappingProxyType({
    "has_symptom": "疾病症状",
    "need_check": "所需检查",
    "common_drug": "常用药品",
    "recommand_drug": "推荐药品",
    "do_eat": "宜吃",
    "no_eat": "忌吃",
    "recommand_eat": "推荐食谱",
    "belongs_to": "属于科室",
    "acompany_with": "并发疾病",
    "drugs_of": "在售药品",
})

RELATIONS_BY_ENTITY_TYPE = MappingProxyType({
    "Disease": frozenset({
        "has_symptom",
        "need_check",
        "common_drug",
        "recommand_drug",
        "do_eat",
        "no_eat",
        "recommand_eat",
        "belongs_to",
        "acompany_with",
    }),
    "Symptom": frozenset({"has_symptom"}),
    "Check": frozenset({"need_check"}),
    "Drug": frozenset({"common_drug", "recommand_drug", "drugs_of"}),
    "Food": frozenset({"do_eat", "no_eat", "recommand_eat"}),
    "Department": frozenset({"belongs_to"}),
    "Producer": frozenset({"drugs_of"}),
})


class GraphService:
    def __init__(
        self,
        graph: Graph | None = None,
        graph_factory: Callable[[], Graph] | None = None,
    ):
        self.graph = graph
        self.graph_factory = graph_factory

    def _graph(self):
        if self.graph is None:
            if self.graph_factory is None:
                raise RuntimeError("Neo4j graph is unavailable")
            self.graph = self.graph_factory()
        return self.graph

    def search_entities(self, query: str, limit: int):
        cypher = """
        MATCH (n)
        WHERE (
            n:Disease OR n:Symptom OR n:Check OR n:Drug OR n:Food
            OR n:Department OR n:Producer
        ) AND n.name CONTAINS $query
        RETURN labels(n)[0] AS type, n.name AS name
        LIMIT $fetch_limit
        """
        records = self._graph().run(
            cypher,
            parameters={"query": query, "fetch_limit": max(limit * 10, limit)},
        ).data()

        normalized_query = query.casefold()
        items = []
        seen = set()
        for record in records:
            entity_type = record.get("type")
            name = record.get("name")
            if entity_type not in ENTITY_LABELS or not name:
                continue
            entity_id = f"{entity_type}:{name}"
            if entity_id in seen:
                continue
            seen.add(entity_id)
            normalized_name = name.casefold()
            score = 0 if normalized_name == normalized_query else (
                1 if normalized_name.startswith(normalized_query) else 2
            )
            items.append({
                "id": entity_id,
                "name": name,
                "type": entity_type,
                "typeLabel": ENTITY_LABELS[entity_type],
                "_score": score,
            })

        items.sort(key=lambda item: (item["_score"], item["name"]))
        return [
            {key: value for key, value in item.items() if key != "_score"}
            for item in items[:limit]
        ]

    def validate_relation_types(self, entity_type: str, relation_types):
        if entity_type not in ENTITY_LABELS:
            raise ValueError("Unknown entity type")

        allowed = RELATIONS_BY_ENTITY_TYPE[entity_type]
        if relation_types is None:
            return sorted(allowed)

        unknown = set(relation_types) - set(RELATION_LABELS)
        if unknown:
            raise ValueError("Unknown relation type")

        invalid = set(relation_types) - set(allowed)
        if invalid:
            raise ValueError("Relation type is not valid for this entity type")

        return list(dict.fromkeys(relation_types))

    def get_neighborhood(self, entity_id: str, relation_types=None, limit: int = 50):
        entity_type, name = self._decode_entity_id(entity_id)
        selected_relations = self.validate_relation_types(
            entity_type,
            relation_types,
        )
        label = entity_type

        totals_cypher = f"""
        MATCH (center:{label})-[r]-(neighbor)
        WHERE center.name = $name AND type(r) IN $relation_types
        RETURN count(DISTINCT neighbor) + 1 AS total_nodes,
               count(r) AS total_edges
        """
        totals_record = self._graph().run(
            totals_cypher,
            parameters={"name": name, "relation_types": selected_relations},
        ).data()
        totals = totals_record[0] if totals_record else {}

        data_cypher = f"""
        MATCH (center:{label})-[r]-(neighbor)
        WHERE center.name = $name AND type(r) IN $relation_types
        RETURN labels(startNode(r))[0] AS source_type,
               startNode(r).name AS source_name,
               properties(startNode(r)) AS source_properties,
               labels(endNode(r))[0] AS target_type,
               endNode(r).name AS target_name,
               properties(endNode(r)) AS target_properties,
               type(r) AS relation_type,
               coalesce(r.name, type(r)) AS relation_name
        LIMIT $limit
        """
        records = self._graph().run(
            data_cypher,
            parameters={
                "name": name,
                "relation_types": selected_relations,
                "limit": limit,
            },
        ).data()

        center_id = f"{entity_type}:{name}"
        nodes = {
            center_id: {
                "id": center_id,
                "name": name,
                "type": entity_type,
                "properties": {},
            }
        }
        edges = {}
        for record in records:
            source = self._node_from_record(
                record,
                "source_type",
                "source_name",
                "source_properties",
            )
            target = self._node_from_record(
                record,
                "target_type",
                "target_name",
                "target_properties",
            )
            if source is None or target is None:
                continue
            nodes[source["id"]] = source
            nodes[target["id"]] = target
            relation_type = record["relation_type"]
            edge_id = f"{relation_type}:{source['id']}->{target['id']}"
            edges[edge_id] = {
                "id": edge_id,
                "source": source["id"],
                "target": target["id"],
                "type": relation_type,
                "label": RELATION_LABELS.get(
                    relation_type,
                    record.get("relation_name", relation_type),
                ),
            }

        total_nodes = int(totals.get("total_nodes", len(nodes)))
        total_edges = int(totals.get("total_edges", len(edges)))
        return {
            "centerId": center_id,
            "nodes": list(nodes.values()),
            "edges": list(edges.values()),
            "truncated": total_edges > len(edges),
            "totalNodes": total_nodes,
            "totalEdges": total_edges,
        }

    @staticmethod
    def _decode_entity_id(entity_id: str):
        decoded = unquote(entity_id)
        entity_type, separator, name = decoded.partition(":")
        if not separator or entity_type not in ENTITY_LABELS or not name:
            raise ValueError("Invalid entity identifier")
        return entity_type, name

    @staticmethod
    def _node_from_record(record, type_key, name_key, properties_key):
        entity_type = record.get(type_key)
        name = record.get(name_key)
        if entity_type not in ENTITY_LABELS or not name:
            return None
        return {
            "id": f"{entity_type}:{name}",
            "name": name,
            "type": entity_type,
            "properties": record.get(properties_key) or {},
        }