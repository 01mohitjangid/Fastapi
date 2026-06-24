"""Database operations for addresses.

This layer sits between the HTTP routes and the database. Keeping the queries
here (rather than in the route handlers) makes the endpoints thin, keeps the SQL
in one place, and makes the operations easy to unit-test in isolation.
"""

from sqlmodel import Session, select

from app.core.logging import get_logger
from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate
from app.utils.geo import haversine_km

logger = get_logger(__name__)


def create_address(session: Session, data: AddressCreate) -> Address:
    """Insert a new address and return the persisted row."""

    address = Address(**data.model_dump())
    session.add(address)
    session.commit()
    session.refresh(address)
    logger.info("Created address id=%s (%s)", address.id, address.name)
    return address


def get_address(session: Session, address_id: int) -> Address | None:
    """Return a single address by id, or ``None`` if it does not exist."""

    return session.get(Address, address_id)


def list_addresses(session: Session, skip: int = 0, limit: int = 100) -> list[Address]:
    """Return a paginated list of addresses ordered by id."""

    statement = select(Address).order_by(Address.id).offset(skip).limit(limit)
    return list(session.exec(statement).all())


def update_address(
    session: Session, address: Address, data: AddressUpdate
) -> Address:
    """Apply a partial update to an existing address and persist it.

    Only fields explicitly provided by the client are changed (``exclude_unset``),
    which is what makes this a true PATCH rather than a full replace.
    """

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(address, field, value)

    session.add(address)
    session.commit()
    session.refresh(address)
    logger.info("Updated address id=%s (fields: %s)", address.id, list(update_data))
    return address


def delete_address(session: Session, address: Address) -> None:
    """Delete an address row."""

    session.delete(address)
    session.commit()
    logger.info("Deleted address id=%s", address.id)


def find_addresses_within_distance(
    session: Session, latitude: float, longitude: float, distance_km: float
) -> list[Address]:
    """Return all addresses within ``distance_km`` of the given coordinates.

    The distance for every stored address is computed with the haversine
    formula and filtered in Python. For a small SQLite-backed address book this
    is simple and correct; a production system at scale would push this into a
    spatial index (e.g. PostGIS) instead.
    """

    addresses = list(session.exec(select(Address)).all())
    within = [
        addr
        for addr in addresses
        if haversine_km(latitude, longitude, addr.latitude, addr.longitude)
        <= distance_km
    ]
    logger.info(
        "Proximity search (%.4f, %.4f) <= %.2f km matched %d/%d addresses",
        latitude, longitude, distance_km, len(within), len(addresses),
    )
    return within
