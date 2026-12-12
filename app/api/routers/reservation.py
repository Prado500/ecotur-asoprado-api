"""Reservation routes (BE-70): a tourist books a package on a date."""

from fastapi import APIRouter, Depends, status

from app.api.dependencies import TouristDep, get_reservation_service
from app.models.reservation import Reservation
from app.schemas.reservation import ReservationCreate, ReservationResponse
from app.services.reservation_service import ReservationService

router = APIRouter()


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
