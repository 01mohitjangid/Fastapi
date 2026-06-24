"""Application entrypoint.

Builds and configures the FastAPI application. Database wiring and the address
routes are added in later steps; for now this exposes a ``/health`` endpoint so
the toolchain can be verified end-to-end.

Run locally with::

    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.routes import addresses
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.db.session import init_db

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown.

    The modern FastAPI ``lifespan`` API replaces the deprecated ``on_event``
    hooks. On startup we configure logging and ensure the database schema
    exists before the app begins serving requests.
    """

    configure_logging()
    logger.info("Starting %s", get_settings().app_name)
    init_db()
    yield
    logger.info("Shutting down %s", get_settings().app_name)


def create_app() -> FastAPI:
    """Application factory — keeps construction testable and explicit."""

    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description="A minimal address book API built with FastAPI and SQLite.",
        version="1.0.0",
        lifespan=lifespan,
    )

    @app.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        """Redirect the bare root URL to the interactive Swagger docs."""

        return RedirectResponse(url="/docs")

    @app.get("/health", tags=["health"], summary="Liveness probe")
    def health() -> dict[str, str]:
        """Return a simple OK payload so callers can confirm the app is up."""

        return {"status": "ok"}

    # Register the address resource routes.
    app.include_router(addresses.router)

    return app


# Module-level ASGI app instance discovered by ``uvicorn app.main:app``.
app = create_app()
