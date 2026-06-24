"""Shared pytest fixtures.

Each test runs against a fresh in-memory SQLite database, completely isolated
from the real ``address_book.db`` file. The app's ``get_session`` dependency is
overridden so the routes use the test database, and a ``TestClient`` is provided
for exercising the HTTP API.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.pool import StaticPool

from app.db.session import get_session
from app.main import app


@pytest.fixture(name="session")
def session_fixture() -> Generator[Session, None, None]:
    """Provide a transactional session backed by a fresh in-memory database."""

    # StaticPool keeps a single shared connection alive so the in-memory schema
    # persists for the duration of the test.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Generator[TestClient, None, None]:
    """Provide a TestClient whose routes use the in-memory test session."""

    def get_session_override() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_payload() -> dict:
    """A valid address payload reused across tests."""

    return {
        "name": "HQ",
        "street": "1 Market St",
        "city": "San Francisco",
        "state": "CA",
        "postal_code": "94105",
        "country": "USA",
        "latitude": 37.7749,
        "longitude": -122.4194,
    }
