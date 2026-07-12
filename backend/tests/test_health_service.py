from unittest.mock import Mock

from py2neo.errors import ServiceUnavailable

from backend.app.config import Settings
from backend.app.services.health_service import HealthService


def make_settings(password):
    return Settings(
        neo4j_uri="http://127.0.0.1:7474",
        neo4j_user="neo4j",
        neo4j_password=password,
    )


def test_health_is_degraded_when_password_is_empty():
    graph = Mock()
    service = HealthService(settings=make_settings(""), graph=graph)

    assert service.status() == {
        "status": "degraded",
        "neo4j": "not_configured",
        "classifier": "ready",
    }
    graph.run.assert_not_called()


def test_graph_creation_is_lazy_and_reused():
    graph = Mock()
    graph.run.return_value.data.return_value = [{"ok": 1}]
    graph_factory = Mock(return_value=graph)
    service = HealthService(
        settings=make_settings("secret"),
        graph_factory=graph_factory,
    )

    graph_factory.assert_not_called()
    service.status()
    service.status()

    graph_factory.assert_called_once()
    assert graph.run.call_count == 2


def test_health_is_degraded_when_graph_connection_fails():
    graph = Mock()
    graph.run.side_effect = OSError("connection refused")
    service = HealthService(settings=make_settings("secret"), graph=graph)

    assert service.status() == {
        "status": "degraded",
        "neo4j": "disconnected",
        "classifier": "ready",
    }


def test_health_is_degraded_when_neo4j_service_is_unavailable():
    graph = Mock()
    graph.run.side_effect = ServiceUnavailable("temporarily unavailable")
    service = HealthService(settings=make_settings("secret"), graph=graph)

    assert service.status() == {
        "status": "degraded",
        "neo4j": "disconnected",
        "classifier": "ready",
    }


def test_health_is_ok_when_graph_query_succeeds():
    graph = Mock()
    graph.run.return_value.data.return_value = [{"ok": 1}]
    service = HealthService(settings=make_settings("secret"), graph=graph)

    assert service.status() == {
        "status": "ok",
        "neo4j": "connected",
        "classifier": "ready",
    }
    graph.run.assert_called_once_with("RETURN 1 AS ok")


def test_close_releases_created_graph_service():
    graph = Mock()
    service = HealthService(settings=make_settings("secret"), graph=graph)

    service.close()

    graph.service.close.assert_called_once()