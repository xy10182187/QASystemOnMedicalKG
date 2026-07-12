from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.entities import router as entities_router
from .api.examples import router as examples_router
from .api.graph import router as graph_router
from .api.health import router as health_router
from .api.qa import router as qa_router
from .config import Settings
from .dependencies import create_graph_service, create_health_service
from .services.qa_service import QAService


@asynccontextmanager
async def lifespan(app):
    yield
    close = getattr(app.state.health_service, "close", None)
    if callable(close):
        close()


def create_app(
    settings=None,
    health_service=None,
    graph_service=None,
    qa_service=None,
):
    resolved_settings = (
        settings if settings is not None else Settings.from_env()
    )
    app = FastAPI(
        title="Medical Knowledge Graph API",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[resolved_settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.settings = resolved_settings
    app.state.health_service = (
        health_service
        if health_service is not None
        else create_health_service(resolved_settings)
    )
    app.state.graph_service = (
        graph_service
        if graph_service is not None
        else create_graph_service(resolved_settings)
    )
    app.state.qa_service = qa_service if qa_service is not None else QAService()
    app.include_router(health_router)
    app.include_router(entities_router)
    app.include_router(graph_router)
    app.include_router(qa_router)
    app.include_router(examples_router)
    return app


app = create_app()