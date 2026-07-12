import logging
from collections.abc import Callable

from py2neo import Graph
from py2neo.errors import (
    ConnectionBroken,
    ConnectionLimit,
    ConnectionUnavailable,
    Neo4jError,
    ProtocolError,
    ServiceUnavailable,
)

from ..config import Settings


logger = logging.getLogger(__name__)
EXPECTED_GRAPH_ERRORS = (
    ConnectionBroken,
    ConnectionLimit,
    ConnectionUnavailable,
    Neo4jError,
    OSError,
    ProtocolError,
    ServiceUnavailable,
)


class HealthService:
    def __init__(
        self,
        settings: Settings,
        graph: Graph | None = None,
        graph_factory: Callable[[], Graph] | None = None,
    ):
        self.settings = settings
        self.graph = graph
        self.graph_factory = graph_factory

    def status(self):
        if not self.settings.neo4j_password:
            return {
                "status": "degraded",
                "neo4j": "not_configured",
                "classifier": "ready",
            }

        try:
            if self.graph is None:
                if self.graph_factory is None:
                    raise ConnectionUnavailable("Neo4j graph is unavailable")
                self.graph = self.graph_factory()
            self.graph.run("RETURN 1 AS ok").data()
        except EXPECTED_GRAPH_ERRORS as error:
            logger.warning(
                "Neo4j health check failed: %s",
                type(error).__name__,
            )
            return {
                "status": "degraded",
                "neo4j": "disconnected",
                "classifier": "ready",
            }

        return {
            "status": "ok",
            "neo4j": "connected",
            "classifier": "ready",
        }

    def close(self):
        if self.graph is None:
            return

        close = getattr(self.graph.service, "close", None)
        if callable(close):
            close()