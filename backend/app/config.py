import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    frontend_origin: str = "http://127.0.0.1:5173"

    @classmethod
    def from_env(cls):
        return cls(
            neo4j_uri=os.getenv("NEO4J_URI", "http://127.0.0.1:7474"),
            neo4j_user=os.getenv("NEO4J_USER", "neo4j"),
            neo4j_password=os.getenv("NEO4J_PASSWORD", ""),
            api_host=os.getenv("API_HOST", "127.0.0.1"),
            api_port=int(os.getenv("API_PORT", "8000")),
            frontend_origin=os.getenv(
                "FRONTEND_ORIGIN",
                "http://127.0.0.1:5173",
            ),
        )