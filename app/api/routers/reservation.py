"""Reservation routes: a tourist books (BE-70), reads (BE-17), pays (BE-16) and cancels (BE-72).

An admin reads everyone's (BE-17, BE-95) and marks as done the refunds owed (BE-72).
"""

from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.api.dependencies import (
    AdminDep,
    TouristDep,
    get_current_admin_user,
    get_payment_service,
    get_reservation_detail_service,
    get_reservation_service,
)
from app.models.reservation import Reservation
from app.repositories.reservation_repository import ListedReservation
from app.schemas.audit import AuditLogResponse
from app.schemas.payment import PaymentStartResponse
from app.schemas.reservation import (
    AdminReservationResponse,
    CreationPeriod,
    OwnReservationResponse,
    OwnReservationsQuery,
    PackageMetricsResponse,
    PlatformMetricsResponse,
    RefundedReservationResponse,
    RefundMark,
    ReservationCountsResponse,
    ReservationCreate,
    ReservationFiguresResponse,
    ReservationFilters,
    ReservationResponse,
)
from app.schemas.reservation_detail import (
    AdminPaymentResponse,
    AdminReservationDetailResponse,
    CancelledReservationResponse,
    OwnPaymentResponse,
    OwnReservationDetailResponse,
    ReservationCancellation,
    UnapprovedPaymentResponse,
)
from app.services.payment_service import PaymentService
from app.services.reservation_detail_service import ReservationDetailService
from app.services.reservation_service import ReservationFigures, ReservationService

router = APIRouter()

# The id of a reservation, bounded to its INTEGER column: PostgreSQL refuses a larger one.
_ReservationId = Annotated[int, Path(gt=0, le=2**31 - 1)]


def _shown[T: OwnReservationResponse](answer: type[T], row: ListedReservation) -> T:
    """Builds the answer for a listed reservation, with its real status and not the column's.

    Args:
        answer: The DTO of the route.
        row: The reservation and its real status, as the service listed them.

    Returns:
        The DTO, ready to send.
    """
    return answer.model_validate(row.reservation).model_copy(update={"status": row.status})


def _shown_figures(figures: ReservationFigures) -> ReservationFiguresResponse:
    """Builds the answer for the figures of a package, or for those of the platform.

    Args:
        figures: The figures, as the service computed them.

    Returns:
        The DTO, with the counts at the same level as the rest.
    """
    return ReservationFiguresResponse(
        **figures.counts._asdict(),
        initiated=figures.initiated,
        confirmed_amount=figures.confirmed_amount,
        conversion_rate=figures.conversion_rate,
    )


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


@router.post(
    "/{reservation_id}/pagos",
    response_model=PaymentStartResponse,
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_200_OK: {"model": PaymentStartResponse}},
)
async def start_payment(
    reservation_id: int,
    tourist: TouristDep,
    response: Response,
    payment_service: PaymentService = Depends(get_payment_service),
) -> PaymentStartResponse:
    """Protected endpoint: a tourist starts paying one of their own reservations (BE-16).

    A reservation has one attempt without a result at most (ADR-0034): 201 when the call
    starts one, 200 with the same body when it gives back the one that waits. The answer is
    where to pay; whether the payment went through arrives later, from the gateway.

    Args:
        reservation_id (int): The reservation to pay.
        tourist (User): The tourist who pays, resolved by the tourist guard.
        response (Response): The answer FastAPI sends, whose code says if the attempt is new.
        payment_service (PaymentService): Injected business-logic service.

    Returns:
        PaymentStartResponse: The pending attempt, its amount, the deadline and the page.
    """
    started = await payment_service.start_payment(reservation_id, tourist)
    if not started.created:
        response.status_code = status.HTTP_200_OK
    return PaymentStartResponse(
        reference=started.attempt.reference,
        status=started.attempt.status,
        amount=started.attempt.amount,
        expires_at=started.expires_at,
        checkout_url=started.checkout.url,
    )


@router.get("/mias", response_model=list[OwnReservationResponse])
async def list_own_reservations(
    query: Annotated[OwnReservationsQuery, Query()],
    tourist: TouristDep,
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> list[OwnReservationResponse]:
    """Protected endpoint: a page of the caller's own reservations of one group (BE-17).

    upcoming (the default) and past are the live ones by their day against today in Colombia;
    cancelled and expired, the ones that did not happen. Each shows its real status. The real
    status and the days of the service also filter, combined with the group (BE-95). Only the
    caller's: whatever the query, nobody reads another account's reservations.

    Args:
        query (OwnReservationsQuery): The group, the filters and the page.
        tourist (User): The tourist who asks, resolved by the tourist guard.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        list[OwnReservationResponse]: The page: upcoming ones soonest first, the others latest
            first.
    """
    rows = await reservation_service.own_reservations(
        tourist,
        query.group,
        status=query.status,
        date_from=query.date_from,
        date_to=query.date_to,
        limit=query.limit,
        offset=query.offset,
    )
    return [_shown(OwnReservationResponse, row) for row in rows]


@router.get("/mias/{reservation_id}", response_model=OwnReservationDetailResponse)
async def get_own_reservation(
    reservation_id: _ReservationId,
    tourist: TouristDep,
    detail_service: ReservationDetailService = Depends(get_reservation_detail_service),
) -> OwnReservationDetailResponse:
    """Protected endpoint: one of the caller's own reservations with its payments (BE-95).

    The payments are the approved ones: the one that confirmed the reservation and those that
    wait to be refunded. The declined, voided and failed ones come apart, in unapproved_payments,
    with the gateway's id and the status; an attempt that waits for its result is in neither list
    (ADR-0046). Another tourist's reservation answers 404, with the body of one that does not
    exist, so nobody learns which reservations exist (ADR-0042). It also says whether it can be
    cancelled now and how much that gives back, and, once cancelled, what is owed and when it was
    paid back (ADR-0047).

    Args:
        reservation_id (int): The reservation to read.
        tourist (User): The tourist who asks, resolved by the tourist guard.
        detail_service (ReservationDetailService): Injected business-logic service.

    Returns:
        OwnReservationDetailResponse: The row of the listing, the two lists of payments and the
            cancellation.
    """
    detail = await detail_service.own_detail(tourist, reservation_id)
    reservation = detail.listed.reservation
    return OwnReservationDetailResponse.model_construct(
        **dict(_shown(OwnReservationResponse, detail.listed)),
        payments=[OwnPaymentResponse.model_validate(payment) for payment in detail.payments],
        unapproved_payments=[
            UnapprovedPaymentResponse.model_validate(payment)
            for payment in detail.unapproved_payments
        ],
        can_cancel=detail.refund_if_cancelled is not None,
        refund_if_cancelled=detail.refund_if_cancelled,
        refund_amount=reservation.refund_amount,
        refunded_at=reservation.refunded_at,
    )


@router.patch("/{reservation_id}/cancelar", response_model=CancelledReservationResponse)
async def cancel_reservation(
    reservation_id: _ReservationId,
    cancellation: ReservationCancellation,
    tourist: TouristDep,
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> CancelledReservationResponse:
    """Protected endpoint: a tourist cancels one of their own reservations, paid or not (BE-72).

    Until the day before the service, in Colombia. The caller sends the refund they read in the
    detail: if it is no longer that one, 409 and nothing is cancelled. Also 409 if it is already
    cancelled, its payment window ended or its day has come; another tourist's answers 404, with
    the body of one that does not exist (ADR-0047).

    Args:
        reservation_id (int): The reservation to cancel.
        cancellation (ReservationCancellation): The refund the tourist read.
        tourist (User): The tourist who cancels, resolved by the tourist guard.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        CancelledReservationResponse: The reservation, cancelled, and what is owed for it.
    """
    reservation = await reservation_service.cancel_own(
        reservation_id, tourist, cancellation.expected_refund
    )
    return CancelledReservationResponse(
        id=reservation.id,
        status=reservation.status,
        refund_amount=reservation.refund_amount or Decimal("0.00"),
    )


@router.patch("/{reservation_id}/devolucion", response_model=RefundedReservationResponse)
async def mark_reservation_refunded(
    reservation_id: _ReservationId,
    mark: RefundMark,
    admin: AdminDep,
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> Reservation:
    """Protected endpoint: an admin marks as done the refund of a cancelled reservation (BE-72).

    For an admin or a superadmin; the route's admin guard is its only role check. ASOPRADO pays
    the refund outside the app, and the receipt is its proof. It cannot be undone: 409 if it is
    already marked, and also if the reservation is owed nothing (ADR-0047).

    Args:
        reservation_id (int): The reservation whose refund was paid.
        mark (RefundMark): The receipt.
        admin (User): The admin or superadmin who marks it, resolved by the admin guard.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        RefundedReservationResponse: The refund, with when it was marked and its receipt.
    """
    return await reservation_service.mark_refunded(reservation_id, mark.refund_receipt, admin)


@router.get(
    "/",
    response_model=list[AdminReservationResponse],
    dependencies=[Depends(get_current_admin_user)],
)
async def list_reservations(
    query: Annotated[ReservationFilters, Query()],
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> list[AdminReservationResponse]:
    """Protected endpoint: a page of the platform's reservations, filtered (BE-17).

    For an admin or a superadmin; the route's admin guard is its only role check (ADR-0012,
    point 3). Six optional filters that combine: the tourist's cedula, the package, the real
    status, live or refund_pending, the days of the service, the days of creation in Colombia and
    a search by the tourist's name or email (BE-95). refund_pending finds the refunds that wait to
    be marked as done (ADR-0047). Each reservation shows its real status, its refund, its
    tourist's cedula, name and email, and whether that account is in the recycle bin; a filter
    that matches nothing answers an empty list.

    Args:
        query (ReservationFilters): The filters, the order and the page.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        list[AdminReservationResponse]: The page, newest first or by the day of the service.
    """
    rows = await reservation_service.matching_reservations(
        cedula=query.cedula,
        service_id=query.service_id,
        status=query.status,
        date_from=query.date_from,
        date_to=query.date_to,
        created_from=query.created_from,
        created_to=query.created_to,
        search=query.search,
        sort=query.sort,
        limit=query.limit,
        offset=query.offset,
    )
    return [_shown(AdminReservationResponse, row) for row in rows]


@router.get(
    "/por-estado",
    response_model=ReservationCountsResponse,
    dependencies=[Depends(get_current_admin_user)],
)
async def count_reservations_by_status(
    query: Annotated[CreationPeriod, Query()],
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> ReservationCountsResponse:
    """Protected endpoint: how many reservations have each real status (BE-18).

    For an admin or a superadmin; the route's admin guard is its only role check. A pending
    reservation whose payment window ended counts as expired. The optional period is a range of
    days of creation in Colombia.

    Args:
        query (CreationPeriod): The period, if any.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        ReservationCountsResponse: The four counts.
    """
    counts = await reservation_service.counts_by_status(query.created_from, query.created_to)
    return ReservationCountsResponse.model_validate(counts._asdict())


@router.get(
    "/por-paquete",
    response_model=PlatformMetricsResponse,
    dependencies=[Depends(get_current_admin_user)],
)
async def get_metrics_by_package(
    query: Annotated[CreationPeriod, Query()],
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> PlatformMetricsResponse:
    """Protected endpoint: the reservations, their value, their rate and the views, by package.

    For an admin or a superadmin; the route's admin guard is its only role check. Every package
    comes, also an inactive one or one in the recycle bin, by id and with no page. Without a
    period it counts every reservation and every view; with one, the reservations created in it
    and the views of its days, in days of Colombia (BE-75, BE-96, ADR-0043, ADR-0044).

    Args:
        query (CreationPeriod): The period, if any.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        PlatformMetricsResponse: The packages, the totals, the total of views and how many
            packages are active.
    """
    metrics = await reservation_service.metrics_by_package(query.created_from, query.created_to)
    return PlatformMetricsResponse(
        active_packages=metrics.active_packages,
        total_views=metrics.total_views,
        totals=_shown_figures(metrics.totals),
        packages=[
            PackageMetricsResponse(
                id=package.id,
                name=package.name,
                base_price=package.base_price,
                party_size=package.party_size,
                is_available=package.is_available,
                deleted_at=package.deleted_at,
                views=package.views,
                reservations=_shown_figures(figures),
            )
            for package, figures in metrics.packages
        ],
    )


# Declared last on purpose: before /mias, /por-estado and /por-paquete it would take their requests.
@router.get("/{reservation_id}", response_model=AdminReservationDetailResponse)
async def get_reservation(
    reservation_id: _ReservationId,
    viewer: AdminDep,
    detail_service: ReservationDetailService = Depends(get_reservation_detail_service),
) -> AdminReservationDetailResponse:
    """Protected endpoint: any reservation with its payments and its changes (BE-95).

    For an admin or a superadmin; the route's admin guard is its only role check. It gives every
    attempt to pay, also the refused ones, and the audit rows of the reservation and of those
    attempts, which the access policy filters by the viewer (ADR-0041, ADR-0042).

    Args:
        reservation_id (int): The reservation to read.
        viewer (User): The admin or superadmin who asks, resolved by the admin guard.
        detail_service (ReservationDetailService): Injected business-logic service.

    Returns:
        AdminReservationDetailResponse: The row of the listing, the payments and the changes.
    """
    detail = await detail_service.platform_detail(viewer, reservation_id)
    return AdminReservationDetailResponse.model_construct(
        **dict(_shown(AdminReservationResponse, detail.listed)),
        payments=[AdminPaymentResponse.model_validate(payment) for payment in detail.payments],
        audit_trail=[AuditLogResponse.model_validate(row) for row in detail.audit_trail],
    )
