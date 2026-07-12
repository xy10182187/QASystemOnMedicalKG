from py2neo import Graph

from .config import Settings
from .services.graph_service import GraphService
from .services.health_service import HealthService


def create_graph(settings: Settings):
    return Graph(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
    )


def create_health_service(settings: Settings, graph=None):
    graph_factory = None
    if graph is None:
        graph_factory = lambda: create_graph(settings)

    return HealthService(
        settings=settings,
        graph=graph,
        graph_factory=graph_factory,
    )


def create_graph_service(settings: Settings, graph=None):
    graph_factory = None
    if graph is None:
        graph_factory = lambda: create_graph(settings)

    return GraphService(graph=graph, graph_factory=graph_factory)