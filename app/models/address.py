"""SQLModel ORM table for an address.

This module owns *persistence* only — the shape of the row stored in SQLite.
Input validation (coordinate ranges, required fields) lives in the Pydantic
schemas under ``app/schemas`` so the API boundary stays the single source of
truth for what callers may send.
"""

from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    """Return a timezone-aware UTC timestamp (used for created/updated stamps)."""

    return datetime.now(timezone.utc)


class Address(SQLModel, table=True):
    """An address row persisted in the ``addresses`` table."""

    __tablename__ = "addresses"

    id: int | None = Field(default=None, primary_key=True)

    # Free-form descriptive fields.
    name: str = Field(index=True, max_length=255, description="Label, e.g. 'Head office'")
    street: str = Field(max_length=255)
    city: str = Field(max_length=128)
    state: str | None = Field(default=None, max_length=128)
    postal_code: str | None = Field(default=None, max_length=32)
    country: str = Field(max_length=128)

    # Geographic coordinates in decimal degrees. Stored as plain floats; range
    # checks are enforced at the schema layer before they ever reach the DB.
    latitude: float = Field(description="Decimal degrees, -90..90")
    longitude: float = Field(description="Decimal degrees, -180..180")

    # Audit timestamps. ``updated_at`` carries an ``onupdate`` hook so the
    # database refreshes it automatically on every UPDATE — not just at insert.
    created_at: datetime = Field(default_factory=_utcnow, nullable=False)
    updated_at: datetime = Field(
        default_factory=_utcnow,
        nullable=False,
        sa_column_kwargs={"onupdate": _utcnow},
    )
