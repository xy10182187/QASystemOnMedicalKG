from backend.app.config import Settings


def test_settings_read_environment(monkeypatch):
    monkeypatch.setenv("NEO4J_URI", "http://neo4j.test:7474")
    monkeypatch.setenv("NEO4J_USER", "reader")
    monkeypatch.setenv("NEO4J_PASSWORD", "secret")
    monkeypatch.setenv("API_PORT", "9000")

    settings = Settings.from_env()

    assert settings.neo4j_uri == "http://neo4j.test:7474"
    assert settings.neo4j_user == "reader"
    assert settings.neo4j_password == "secret"
    assert settings.api_port == 9000