"""Reservation routes: a tourist books a package on a date (BE-70) and reads them (BE-17)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import TouristDep, get_reservation_service
from app.models.reservation import Reservation
from app.repositories.reservation_repository import ListedReservation
from app.schemas.reservation import (
    OwnReservationResponse,
    OwnReservationsQuery,
    ReservationCreate,
    ReservationResponse,
)
from app.services.reservation_service import ReservationService

router = APIRouter()


def _shown[T: OwnReservationResponse](answer: type[T], row: ListedReservation) -> T:
    """Builds the answer for a listed reservation, with its real status and not the column's.

    Args:
        answer: The DTO of the route.
        row: The reservation and its real status, as the service listed them.

    Returns:
        The DTO, ready to send.
    """
    return answer.model_validate(row.reservation).model_copy(update={"status": row.status})


@router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    booking: ReservationCreate,
    tourist: TouristDep,
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> Reservation:
    """Protected endpoint: a tourist books a package on a date.

    The answer is the pending reservation with the instant its payment window ends; the
    window's length is a setting, so the answer gives the instant and no text names a length.

    Args:
        booking (ReservationCreate): The package and the date.
        tourist (User): The tourist who books, resolved by the tourist guard.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        ReservationResponse: The stored reservation, with the cedula of its tourist.
    """
    return await reservation_service.create_reservation(booking, tourist)


@router.get("/mias", response_model=list[OwnReservationResponse])
async def list_own_reservations(
    query: Annotated[OwnReservationsQuery, Query()],
    tourist: TouristDep,
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> list[OwnReservationResponse]:
    """Protected endpoint: a page of the caller's own reservations of one group (BE-17).

    upcoming (the default) and past are the live ones by their day against today in Colombia;
    cancelled and expired, the ones that did not happen. Each shows its real status. Only the
    caller's: whatever the query, nobody reads another account's reservations.

    Args:
        query (OwnReservationsQuery): The group and the page.
        tourist (User): The tourist who asks, resolved by the tourist guard.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        list[OwnReservationResponse]: The page: upcoming ones soonest first, the others latest
            first.
    """
    rows = await reservation_service.own_reservations(
        tourist, query.group, limit=query.limit, offset=query.offset
    )
    return [_shown(OwnReservationResponse, row) for row in rows]
