"""Pydantic schemas for the address API.

These models are the *validation boundary*: every value a client sends is
checked here (required fields, string lengths, and — most importantly — that
coordinates fall within valid latitude/longitude ranges) before it touches the
database.

Three request/response shapes are provided:

    AddressCreate  -> all fields required (POST body)
    AddressUpdate  -> all fields optional (PATCH body, partial update)
    AddressRead    -> what the API returns (includes id + timestamps)
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# Coordinate bounds expressed once and reused, so the rules never drift.
LATITUDE_MIN, LATITUDE_MAX = -90.0, 90.0
LONGITUDE_MIN, LONGITUDE_MAX = -180.0, 180.0


class AddressBase(BaseModel):
    """Fields shared by create and read schemas, with validation rules."""

    # Trim surrounding whitespace before validating, so values like "   " are
    # reduced to "" and correctly rejected by the ``min_length`` rules below.
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=255, description="Label for the address")
    street: str = Field(..., min_length=1, max_length=255)
    city: str = Field(..., min_length=1, max_length=128)
    state: str | None = Field(default=None, max_length=128)
    postal_code: str | None = Field(default=None, max_length=32)
    country: str = Field(..., min_length=1, max_length=128)

    latitude: float = Field(
        ...,
        ge=LATITUDE_MIN,
        le=LATITUDE_MAX,
        description="Latitude in decimal degrees (-90..90)",
    )
    longitude: float = Field(
        ...,
        ge=LONGITUDE_MIN,
        le=LONGITUDE_MAX,
        description="Longitude in decimal degrees (-180..180)",
    )


class AddressCreate(AddressBase):
    """Request body for creating an address — every base field is required."""


class AddressUpdate(BaseModel):
    """Request body for a partial update — every field is optional.

    Only the fields present in the request are changed; coordinate ranges are
    still validated when supplied.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=255)
    street: str | None = Field(default=None, min_length=1, max_length=255)
    city: str | None = Field(default=None, min_length=1, max_length=128)
    state: str | None = Field(default=None, max_length=128)
    postal_code: str | None = Field(default=None, max_length=32)
    country: str | None = Field(default=None, min_length=1, max_length=128)
    latitude: float | None = Field(default=None, ge=LATITUDE_MIN, le=LATITUDE_MAX)
    longitude: float | None = Field(default=None, ge=LONGITUDE_MIN, le=LONGITUDE_MAX)


class AddressRead(AddressBase):
    """Response model returned to clients."""

    # ``from_attributes`` lets FastAPI build this directly from a SQLModel row.
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
