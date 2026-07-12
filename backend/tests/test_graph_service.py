import pytest

from backend.app.services.graph_service import GraphService


class FakeCursor:
    def __init__(self, records):
        self.records = records

    def data(self):
        return self.records


class FakeGraph:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def run(self, cypher, parameters=None):
        self.calls.append((cypher, parameters))
        return FakeCursor(self.responses.pop(0))


def test_entity_search_orders_exact_prefix_and_substring_without_interpolation():
    graph = FakeGraph([[
        {"type": "Disease", "name": "糖尿病前期"},
        {"type": "Disease", "name": "妊娠糖尿病"},
        {"type": "Disease", "name": "糖尿病"},
    ]])
    service = GraphService(graph=graph)

    items = service.search_entities("糖尿病", 3)

    assert [item["name"] for item in items] == [
        "糖尿病",
        "糖尿病前期",
        "妊娠糖尿病",
    ]
    assert "糖尿病" not in graph.calls[0][0]
    assert graph.calls[0][1]["query"] == "糖尿病"


def test_neighborhood_rejects_unknown_relation_before_running_query():
    graph = FakeGraph([])
    service = GraphService(graph=graph)

    with pytest.raises(ValueError):
        service.get_neighborhood(
            "Disease:糖尿病",
            relation_types=["unsafe_relation"],
            limit=20,
        )

    assert graph.calls == []