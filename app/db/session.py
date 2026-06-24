"""Database engine and session management.

Creates a single SQLModel/SQLAlchemy engine for the configured database URL and
exposes:

    init_db()     -> create tables on startup (called from the app lifespan)
    get_session() -> FastAPI dependency yielding a scoped Session per request
"""

from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# SQLite + FastAPI run requests across a thread pool, so the default
# single-thread guard must be relaxed. The guard is irrelevant for other DBs.
_connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

# One engine for the whole process; SQLAlchemy pools connections internally.
engine = create_engine(
    settings.database_url,
    echo=False,                 # set True for verbose SQL during debugging
    connect_args=_connect_args,
)


def init_db() -> None:
    """Create database tables for all registered models.

    Importing the models module ensures the ``Address`` table is registered on
    ``SQLModel.metadata`` before ``create_all`` runs. Existing tables are left
    untouched, so this is safe to call on every startup.
    """

    import app.models.address  # noqa: F401  (import registers the table)

    SQLModel.metadata.create_all(engine)
    logger.info("Database ready at %s", settings.database_url)


def get_session() -> Generator[Session, None, None]:
    """Yield a database session, guaranteeing it is closed after the request."""

    with Session(engine) as session:
        yield session
