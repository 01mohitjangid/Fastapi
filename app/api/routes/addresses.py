"""HTTP routes for the address resource.

Thin handlers that validate input via Pydantic schemas, delegate the actual
work to the ``crud`` layer, and translate "not found" into proper 404s. The
proximity-search route is declared before ``/{address_id}`` so the literal path
"nearby" is never mistaken for an id.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.crud import address as crud
from app.db.session import get_session
from app.schemas.address import AddressCreate, AddressRead, AddressUpdate

router = APIRouter(prefix="/addresses", tags=["addresses"])


@router.post(
    "",
    response_model=AddressRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create an address",
)
def create_address(
    payload: AddressCreate,
    session: Session = Depends(get_session),
) -> AddressRead:
    """Create a new address. Coordinates are validated by the schema."""

    return crud.create_address(session, payload)


@router.get(
    "",
    response_model=list[AddressRead],
    summary="List addresses",
)
def list_addresses(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Max records to return"),
    session: Session = Depends(get_session),
) -> list[AddressRead]:
    """Return a paginated list of all addresses."""

    return crud.list_addresses(session, skip=skip, limit=limit)


@router.get(
    "/nearby",
    response_model=list[AddressRead],
    summary="Find addresses within a distance of a location",
)
def find_nearby(
    latitude: float = Query(..., ge=-90, le=90, description="Center latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Center longitude"),
    distance_km: float = Query(..., gt=0, description="Search radius in kilometres"),
    session: Session = Depends(get_session),
) -> list[AddressRead]:
    """Return every address within ``distance_km`` of the given coordinates."""

    return crud.find_addresses_within_distance(
        session, latitude=latitude, longitude=longitude, distance_km=distance_km
    )


@router.get(
    "/{address_id}",
    response_model=AddressRead,
    summary="Get an address by id",
)
def get_address(
    address_id: int,
    session: Session = Depends(get_session),
) -> AddressRead:
    """Return a single address, or 404 if it does not exist."""

    address = crud.get_address(session, address_id)
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address {address_id} not found",
        )
    return address


@router.patch(
    "/{address_id}",
    response_model=AddressRead,
    summary="Update an address",
)
def update_address(
    address_id: int,
    payload: AddressUpdate,
    session: Session = Depends(get_session),
) -> AddressRead:
    """Partially update an existing address, or 404 if it does not exist."""

    address = crud.get_address(session, address_id)
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address {address_id} not found",
        )
    return crud.update_address(session, address, payload)


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an address",
)
def delete_address(
    address_id: int,
    session: Session = Depends(get_session),
) -> None:
    """Delete an address, or 404 if it does not exist."""

    address = crud.get_address(session, address_id)
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address {address_id} not found",
        )
    crud.delete_address(session, address)
