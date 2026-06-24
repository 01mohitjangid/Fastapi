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

    address = crud.get_address(session, address_id)
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address {address_id} not found",
        )
    crud.delete_address(session, address)
