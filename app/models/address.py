from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Address(SQLModel, table=True):
    __tablename__ = "addresses"

    id: int | None = Field(default=None, primary_key=True)

    name: str = Field(index=True, max_length=255, description="Label, e.g. 'Head office'")
    street: str = Field(max_length=255)
    city: str = Field(max_length=128)
    state: str | None = Field(default=None, max_length=128)
    postal_code: str | None = Field(default=None, max_length=32)
    country: str = Field(max_length=128)

    latitude: float = Field(description="Decimal degrees, -90..90")
    longitude: float = Field(description="Decimal degrees, -180..180")

    created_at: datetime = Field(default_factory=_utcnow, nullable=False)
    updated_at: datetime = Field(
        default_factory=_utcnow,
        nullable=False,
        sa_column_kwargs={"onupdate": _utcnow},
    )
