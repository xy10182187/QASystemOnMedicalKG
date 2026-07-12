#!/usr/bin/env python3
"""Idempotently repair relationship stages skipped by an interrupted import."""

from collections.abc import Iterable
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.config import Settings
from backend.app.dependencies import create_graph
from build_medicalgraph import MedicalGraph


RELATION_SPECS = (
    ("Disease", "Symptom", "has_symptom", "症状", 16),
    ("Disease", "Disease", "acompany_with", "并发症", 17),
    ("Disease", "Department", "belongs_to", "所属科室", 18),
)


def chunks(items: list[list[str]], size: int) -> Iterable[list[list[str]]]:
    for index in range(0, len(items), size):
        yield items[index:index + size]


def repair_relationships(graph, batch_size: int = 500) -> dict[str, int]:
    source = MedicalGraph(graph=graph)
    with redirect_stdout(StringIO()):
        data = source.read_nodes()
    repaired = {}

    for start_label, end_label, relation_type, relation_name, data_index in RELATION_SPECS:
        pairs = sorted({tuple(pair) for pair in data[data_index]})
        cypher = f"""
        UNWIND $pairs AS pair
        MATCH (start:{start_label} {{name: pair[0]}})
        MATCH (end:{end_label} {{name: pair[1]}})
        MERGE (start)-[relation:{relation_type}]->(end)
        ON CREATE SET relation.name = $relation_name
        RETURN count(relation) AS matched
        """
        matched = 0
        for batch in chunks([list(pair) for pair in pairs], batch_size):
            records = graph.run(
                cypher,
                parameters={"pairs": batch, "relation_name": relation_name},
            ).data()
            matched += records[0]["matched"] if records else 0
        repaired[relation_type] = matched

    return repaired


def main() -> None:
    settings = Settings.from_env()
    if not settings.neo4j_password:
        raise SystemExit("NEO4J_PASSWORD must be configured")
    graph = create_graph(settings)
    print(repair_relationships(graph))


if __name__ == "__main__":
    main()