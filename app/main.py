"""Application entrypoint.

Builds and configures the FastAPI application. Database wiring and the address
routes are added in later steps; for now this exposes a ``/health`` endpoint so
the toolchain can be verified end-to-end.

Run locally with::

    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown.

    The modern FastAPI ``lifespan`` API replaces the deprecated ``on_event``
    hooks. Step 2 will create the database tables here.
    """

    configure_logging()
    logger.info("Starting %s", get_settings().app_name)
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

    @app.get("/health", tags=["health"], summary="Liveness probe")
    def health() -> dict[str, str]:
        """Return a simple OK payload so callers can confirm the app is up."""

        return {"status": "ok"}

    return app


# Module-level ASGI app instance discovered by ``uvicorn app.main:app``.
app = create_app()
