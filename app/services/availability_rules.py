"""Availability rules of a package: its windows, the days it may open and the day it books.

The rules work on spans of dates, (first day, last day) with both ends included, so they are
tested without a database or a request (ADR-0027). Today is the date in Colombia, on a fixed
UTC-5 as in scripts/check_docs.py: the country has no daylight saving time, and a fixed offset
needs no time zone database, which Windows lacks without the tzdata package.
"""

from collections.abc import Collection, Sequence
from datetime import UTC, date, datetime, timedelta, timezone

from app.core.exceptions import BusinessRuleViolationError, NoBookableDayLeftError
from app.models.service import AvailabilityMode

COLOMBIA_TZ = timezone(timedelta(hours=-5), "America/Bogota")
"""Colombia's time zone: a fixed UTC-5, without daylight saving time."""

OFFER_HORIZON_DAYS = 365
"""How far ahead a request may open a day: up to today plus this many days (ADR-0027)."""

type Span = tuple[date, date]
"""A window as (first day, last day), both included."""


def utc_now() -> datetime:
    """Returns the current instant in UTC.

    It is the one clock these rules read, so a test fixes the date in a single place.

    Returns:
        A timezone-aware datetime in UTC.
    """
    return datetime.now(UTC)


def colombia_today() -> date:
    """Returns today's date in Colombia, the day against which "past" is measured (ADR-0027).

    Returns:
        The calendar date in Colombia at this instant.
    """
    return utc_now().astimezone(COLOMBIA_TZ).date()


def check_availability(
    mode: AvailabilityMode, stored: Sequence[Span], requested: Sequence[Span], today: date
) -> None:
    """Checks that a package may keep the requested windows in the given mode.

    A package in always has no window, and one in date_ranges has at least one. A request
    opens no day before today nor after the offer horizon, and only the days it opens are
    judged: a stored window that started in the past can be sent again, or shortened, and is
    still accepted (ADR-0027). A creation has nothing stored, so every day it offers is new.

    Args:
        mode: The mode the package will have.
        stored: The windows the package has now; empty for a new package.
        requested: The windows the package will have, none overlapping another.
        today: Today's date in Colombia.

    Raises:
        BusinessRuleViolationError: If the mode and the windows do not go together, or the
            request opens a day before today or after today plus OFFER_HORIZON_DAYS.
    """
    if mode is AvailabilityMode.always and requested:
        raise BusinessRuleViolationError(
            detail="Un paquete disponible todos los días no lleva franjas de fechas."
        )
    if mode is AvailabilityMode.date_ranges and not requested:
        raise BusinessRuleViolationError(
            detail="Un paquete por franjas de fechas necesita al menos una franja."
        )
    last_day = today + timedelta(days=OFFER_HORIZON_DAYS)
    if _opens_a_day_outside(stored, requested, today, last_day):
        raise BusinessRuleViolationError(
            detail=(
                "Las fechas que se añaden a las franjas deben estar entre hoy y los próximos "
                f"{OFFER_HORIZON_DAYS} días."
            )
        )


def offers_day(mode: AvailabilityMode, windows: Sequence[Span], day: date) -> bool:
    """Tells whether a package offers a day, by its mode and its windows (ADR-0002).

    A package in always offers every day, and one in date_ranges the days its windows cover. A
    malformed package offers none: one in always that keeps windows, or one in date_ranges
    without them, which only SQL leaves (ADR-0027). Lead time and horizon are judged apart, by
    check_reservation_day.

    Args:
        mode: The package's mode.
        windows: The package's windows.
        day: The day asked for.

    Returns:
        True if the package offers the day.
    """
    if mode is AvailabilityMode.always:
        return not windows
    return any(start <= day <= end for start, end in windows)


def check_reservation_day(day: date, today: date, min_lead_days: int) -> None:
    """Checks that a day may be booked today: past the lead time and within the horizon.

    The lead time is the package's own (ADR-0002): an admin sets it, and it is 1 if nobody
    does (ADR-0038). The horizon is the one of ADR-0027, so no reservation freezes today's
    price on a day more than a year away (ADR-0028).

    Args:
        day: The day asked for.
        today: Today's date in Colombia.
        min_lead_days: The package's minimum lead time, in days; at least 1.

    Raises:
        BusinessRuleViolationError: If the day comes before today plus min_lead_days, or after
            today plus OFFER_HORIZON_DAYS.
    """
    first_day, last_day = bookable_span(today, min_lead_days)
    if day < first_day:
        raise BusinessRuleViolationError(
            detail="La fecha de la reserva no cumple la antelación mínima del paquete."
        )
    if day > last_day:
        raise BusinessRuleViolationError(
            detail=f"La fecha de la reserva no puede estar a más de {OFFER_HORIZON_DAYS} días."
        )


def bookable_span(today: date, min_lead_days: int) -> Span:
    """Returns the days a package may be booked today: from its lead time to the horizon.

    It is the one definition of those bounds: check_reservation_day judges a booking with it
    and the availability query (BE-17) answers within it, so both say the same of every day.

    Args:
        today: Today's date in Colombia.
        min_lead_days: The package's minimum lead time, in days; at least 1.

    Returns:
        The first and the last day that may be booked, both included; the first comes after
        the last when the lead time passes the horizon.
    """
    return today + timedelta(days=min_lead_days), today + timedelta(days=OFFER_HORIZON_DAYS)


def open_days(
    mode: AvailabilityMode,
    windows: Sequence[Span],
    requested: Span,
    bookable: Span,
    held: Collection[date],
) -> list[date]:
    """Returns the days of a range a package may be booked on, by date (BE-17, ADR-0002).

    A day is open when it lies in the requested range and in the bookable span, the package
    offers it (offers_day) and no live reservation holds it. A day outside the bookable span
    is left out, not refused: a client asks for whole months without knowing today. Only the
    days of both spans are walked, so a range of years costs no more than the horizon.

    Args:
        mode: The package's mode.
        windows: The package's windows.
        requested: The range asked for, both ends included.
        bookable: The days that may be booked today (bookable_span).
        held: The days a live reservation of the package holds.

    Returns:
        The open days, from the first to the last; empty when there is none.
    """
    first_day = max(requested[0], bookable[0])
    last_day = min(requested[1], bookable[1])
    days = (first_day + timedelta(days=n) for n in range((last_day - first_day).days + 1))
    return [day for day in days if offers_day(mode, windows, day) and day not in held]


def check_lead_time(
    mode: AvailabilityMode, windows: Sequence[Span], today: date, min_lead_days: int
) -> None:
    """Checks that a lead time leaves the package at least one day to book (ADR-0038).

    It asks bookable_span and open_days, the functions of the public calendar, so the refusal
    and the calendar cannot disagree. Reservations do not count: the rule looks at what the
    package offers, not at what is already taken.

    Args:
        mode: The mode the package will have.
        windows: The windows the package will have.
        today: Today's date in Colombia.
        min_lead_days: The minimum lead time the package will have, in days; at least 1.

    Raises:
        NoBookableDayLeftError: If the package offers no day between today plus min_lead_days
            and today plus OFFER_HORIZON_DAYS.
    """
    bookable = bookable_span(today, min_lead_days)
    if not open_days(mode, windows, bookable, bookable, ()):
        raise NoBookableDayLeftError(
            detail=(
                "Con esa antelación mínima el paquete se queda sin fechas para reservar. "
                "Amplíe sus fechas o baje la antelación."
            )
        )


def _merged(spans: Sequence[Span]) -> list[Span]:
    """Joins the spans that overlap or touch, so every covered day lies in exactly one block.

    Args:
        spans: Windows in any order; they may overlap.

    Returns:
        The blocks by first day, with at least one uncovered day between two of them.
    """
    blocks: list[Span] = []
    for start, end in sorted(spans):
        if blocks and (start - blocks[-1][1]).days <= 1:
            blocks[-1] = (blocks[-1][0], max(blocks[-1][1], end))
        else:
            blocks.append((start, end))
    return blocks


def _opens_a_day_outside(
    stored: Sequence[Span], requested: Sequence[Span], first_day: date, last_day: date
) -> bool:
    """Tells whether the requested windows offer a day out of bounds that the stored ones do not.

    The part of each requested window before first_day, and the part after last_day, must lie
    inside one stored block. It compares spans, not days one by one, so a window decades long
    costs the same as a single date.

    Args:
        stored: The windows the package has now.
        requested: The windows the package will have.
        first_day: The first day a request may open.
        last_day: The last day a request may open.

    Returns:
        True if some day outside [first_day, last_day] is offered by the request and not now.
    """
    blocks = _merged(stored)
    for start, end in requested:
        outside: list[Span] = []
        if start < first_day:
            outside.append((start, min(end, first_day - timedelta(days=1))))
        if end > last_day:
            outside.append((max(start, last_day + timedelta(days=1)), end))
        for part_start, part_end in outside:
            if not any(low <= part_start and part_end <= high for low, high in blocks):
                return True
    return False
