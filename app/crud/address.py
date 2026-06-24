from sqlmodel import Session, select

from app.core.logging import get_logger
from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate
from app.utils.geo import haversine_km

logger = get_logger(__name__)


def create_address(session: Session, data: AddressCreate) -> Address:
    address = Address(**data.model_dump())
    session.add(address)
    session.commit()
    session.refresh(address)
    logger.info("Created address id=%s (%s)", address.id, address.name)
    return address


def get_address(session: Session, address_id: int) -> Address | None:
    return session.get(Address, address_id)


def list_addresses(session: Session, skip: int = 0, limit: int = 100) -> list[Address]:
    statement = select(Address).order_by(Address.id).offset(skip).limit(limit)
    return list(session.exec(statement).all())


def update_address(
    session: Session, address: Address, data: AddressUpdate
) -> Address:

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(address, field, value)

    session.add(address)
    session.commit()
    session.refresh(address)
    logger.info("Updated address id=%s (fields: %s)", address.id, list(update_data))
    return address


def delete_address(session: Session, address: Address) -> None:
    session.delete(address)
    session.commit()
    logger.info("Deleted address id=%s", address.id)


def find_addresses_within_distance(
    session: Session, latitude: float, longitude: float, distance_km: float
) -> list[Address]:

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
