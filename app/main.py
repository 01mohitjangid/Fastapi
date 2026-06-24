"""Application entrypoint.

Builds and configures the FastAPI application: logging, database startup, a
request-logging middleware, the ``/health`` probe, and the address routes.

Run locally with::

    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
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

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """Log every incoming request with its method, path and status code."""

        response = await call_next(request)
        logger.info(
            "%s %s -> %s", request.method, request.url.path, response.status_code
        )
        return response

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
