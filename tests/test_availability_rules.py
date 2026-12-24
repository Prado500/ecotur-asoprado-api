"""Unit tests of the availability rules of a package (ADR-0027, BE-73; ADR-0028, BE-70; BE-17).

Pure functions over spans of dates: no database and no request. Today is 15 Dec 2026, the day
of the table David decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from app.core.exceptions import BusinessRuleViolationError, NoBookableDayLeftError
from app.models.service import AvailabilityMode
from app.services import availability_rules
from app.services.availability_rules import (
    Span,
    bookable_span,
    check_availability,
    check_lead_time,
    check_reservation_day,
    colombia_today,
    offers_day,
    open_days,
)

TODAY = date(2026, 12, 15)
HORIZON = date(2027, 12, 15)  # today plus 365 days, written out so the number is pinned
DECEMBER: Span = (date(2026, 12, 1), date(2026, 12, 31))
FIRST_TEN: Span = (date(2026, 12, 1), date(2026, 12, 10))
LATE_DECEMBER: Span = (date(2026, 12, 20), date(2026, 12, 31))
# A window stored before the horizon rule, or by SQL, that ends after today's horizon.
BEYOND: Span = (date(2027, 12, 10), date(2028, 1, 31))


@pytest.mark.parametrize(
    ("stored", "requested"),
    [
        pytest.param(
            [DECEMBER],
            [DECEMBER, (date(2027, 1, 5), date(2027, 1, 10))],
            id="d11-resend-december-and-add-january",
        ),
        pytest.param([DECEMBER], [(date(2026, 12, 1), date(2026, 12, 20))], id="d11-shorten"),
        pytest.param([DECEMBER], [DECEMBER], id="resend-a-started-window"),
        pytest.param(
            [(date(2026, 12, 1), date(2026, 12, 20))], [DECEMBER], id="stretch-a-started-window"
        ),
        pytest.param(
            [FIRST_TEN, (date(2026, 12, 11), date(2026, 12, 31))],
            [DECEMBER],
            id="join-two-touching-windows",
        ),
        pytest.param([], [(TODAY, TODAY)], id="create-today"),
        pytest.param([], [(TODAY, HORIZON)], id="create-up-to-the-horizon"),
        pytest.param(
            [BEYOND], [(date(2027, 12, 1), BEYOND[1])], id="stretch-back-a-window-past-the-horizon"
        ),
    ],
)
def test_a_request_that_opens_no_day_out_of_bounds_is_accepted(
    stored: list[Span], requested: list[Span]
) -> None:
    """Happy path and edge cases: only the days a request opens are judged, today included."""
    check_availability(AvailabilityMode.date_ranges, stored, requested, TODAY)


@pytest.mark.parametrize(
    ("stored", "requested"),
    [
        pytest.param([], [DECEMBER], id="d11-create-december"),
        pytest.param(
            [DECEMBER], [(date(2026, 11, 25), date(2026, 12, 31))], id="d11-stretch-into-november"
        ),
        pytest.param(
            [LATE_DECEMBER], [FIRST_TEN, LATE_DECEMBER], id="d11-add-a-window-that-already-passed"
        ),
        pytest.param(
            [(date(2026, 12, 1), date(2026, 12, 5))], [FIRST_TEN], id="stretch-within-the-past"
        ),
        pytest.param(
            [FIRST_TEN, (date(2026, 12, 12), date(2026, 12, 31))],
            [DECEMBER],
            id="fill-a-past-gap",
        ),
        pytest.param([], [(TODAY - timedelta(days=1), TODAY)], id="create-from-yesterday"),
        pytest.param(
            [], [(TODAY, HORIZON + timedelta(days=1))], id="create-one-day-past-the-horizon"
        ),
        pytest.param(
            [BEYOND], [(BEYOND[0], date(2028, 2, 1))], id="stretch-forward-past-the-horizon"
        ),
    ],
)
def test_a_request_that_opens_a_day_out_of_bounds_is_rejected(
    stored: list[Span], requested: list[Span]
) -> None:
    """Unhappy path: a new day before today or after the horizon is a business rule violation."""
    with pytest.raises(BusinessRuleViolationError):
        check_availability(AvailabilityMode.date_ranges, stored, requested, TODAY)


def test_always_takes_no_window() -> None:
    """Unhappy path: a package in always cannot list windows, even valid ones."""
    with pytest.raises(BusinessRuleViolationError):
        check_availability(AvailabilityMode.always, [], [LATE_DECEMBER], TODAY)


def test_always_without_windows_is_accepted_even_if_some_were_stored() -> None:
    """Edge case: switching to always leaves no window, whatever the package had (decision 4)."""
    check_availability(AvailabilityMode.always, [DECEMBER], [], TODAY)


def test_date_ranges_needs_at_least_one_window() -> None:
    """Unhappy path: a package in date_ranges with no window could never be booked."""
    with pytest.raises(BusinessRuleViolationError):
        check_availability(AvailabilityMode.date_ranges, [DECEMBER], [], TODAY)


@pytest.mark.parametrize(
    ("instant", "expected"),
    [
        pytest.param(datetime(2026, 12, 16, 4, 59, tzinfo=UTC), TODAY, id="23h59-in-bogota"),
        pytest.param(
            datetime(2026, 12, 16, 5, 0, tzinfo=UTC), date(2026, 12, 16), id="midnight-in-bogota"
        ),
    ],
)
def test_today_is_the_date_in_colombia(
    monkeypatch: pytest.MonkeyPatch, instant: datetime, expected: date
) -> None:
    """Edge case: from 19:00 in Bogotá, UTC is already on the next day; today is still Bogotá's."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: instant)

    assert colombia_today() == expected


def test_the_clock_is_utc() -> None:
    """Edge case: the clock the rules read carries its time zone, UTC."""
    assert availability_rules.utc_now().tzinfo is UTC


# === Which day a package offers, and which day may be booked (BE-70, ADR-0028) ===

ALWAYS, DATE_RANGES = AvailabilityMode.always, AvailabilityMode.date_ranges
JANUARY: Span = (date(2027, 1, 5), date(2027, 1, 10))


@pytest.mark.parametrize(
    ("mode", "windows", "day", "expected"),
    [
        pytest.param(ALWAYS, [], date(2027, 3, 1), True, id="always-any-day"),
        pytest.param(ALWAYS, [JANUARY], date(2027, 1, 6), False, id="always-with-windows"),
        pytest.param(DATE_RANGES, [], date(2027, 1, 6), False, id="date-ranges-without-windows"),
        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 5), True, id="first"),
        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 10), True, id="last"),
        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 1), False, id="gap"),
        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 11), False, id="after"),
        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2026, 12, 19), False, id="before"),
    ],
)
def test_a_package_offers_the_days_of_its_mode_and_windows(
    mode: AvailabilityMode, windows: list[Span], day: date, expected: bool
) -> None:
    """Happy path and edges: both ends of a window count; a malformed package offers nothing."""
    assert offers_day(mode, windows, day) is expected


@pytest.mark.parametrize(
    "day",
    [
        pytest.param(date(2026, 12, 16), id="tomorrow"),
        pytest.param(HORIZON, id="up-to-the-horizon"),
    ],
)
def test_a_day_from_tomorrow_to_the_horizon_may_be_booked(day: date) -> None:
    """Happy path and edges: with the lead time of 1 day every package has, tomorrow is open."""
    check_reservation_day(day, TODAY, 1)


@pytest.mark.parametrize(
    "day",
    [
        pytest.param(TODAY, id="today"),
        pytest.param(date(2026, 12, 14), id="yesterday"),
        pytest.param(HORIZON + timedelta(days=1), id="one-day-past-the-horizon"),
    ],
)
def test_today_a_past_day_or_one_past_the_horizon_may_not_be_booked(day: date) -> None:
    """Unhappy path: nobody books for today (decision A3) nor beyond 365 days (decision B2)."""
    with pytest.raises(BusinessRuleViolationError):
        check_reservation_day(day, TODAY, 1)


def test_the_lead_time_is_the_package_own() -> None:
    """Edge case: the rule reads the package's lead time; with 3 days, the third is the first."""
    with pytest.raises(BusinessRuleViolationError):
        check_reservation_day(date(2026, 12, 17), TODAY, 3)
    check_reservation_day(date(2026, 12, 18), TODAY, 3)


@pytest.mark.parametrize(
    ("min_lead_days", "expected"),
    [
        pytest.param(1, (date(2026, 12, 16), HORIZON), id="a-day-of-lead-time"),
        pytest.param(3, (date(2026, 12, 18), HORIZON), id="three-days-of-lead-time"),
    ],
)
def test_the_bookable_span_runs_from_the_lead_time_to_the_horizon(
    min_lead_days: int, expected: Span
) -> None:
    """Happy path and edge: the span check_reservation_day judges by, and the calendar uses."""
    assert bookable_span(TODAY, min_lead_days) == expected


BOOKABLE: Span = (date(2026, 12, 16), HORIZON)


def _days(first: date, last: date) -> list[date]:
    """Every day from first to last, both included."""
    return [first + timedelta(days=n) for n in range((last - first).days + 1)]


@pytest.mark.parametrize(
    ("requested", "expected"),
    [
        pytest.param(
            (date(2026, 12, 14), date(2026, 12, 20)),
            _days(date(2026, 12, 16), date(2026, 12, 20)),
            id="from-yesterday-leaves-out-yesterday-and-today",
        ),
        pytest.param(
            (HORIZON - timedelta(days=1), HORIZON + timedelta(days=5)),
            [HORIZON - timedelta(days=1), HORIZON],
            id="past-the-horizon-is-left-out",
        ),
        pytest.param((date(2026, 11, 1), date(2026, 11, 30)), [], id="a-month-in-the-past"),
        pytest.param((date(2028, 1, 1), date(2028, 1, 31)), [], id="a-month-past-the-horizon"),
        pytest.param((TODAY, TODAY), [], id="only-today"),
        pytest.param(
            (date(2026, 12, 16), date(2026, 12, 16)), [date(2026, 12, 16)], id="only-tomorrow"
        ),
        pytest.param(
            (date(2020, 1, 1), date(2035, 12, 31)), _days(*BOOKABLE), id="years-give-the-span"
        ),
    ],
)
def test_open_days_are_the_bookable_days_of_the_range(
    requested: Span, expected: list[date]
) -> None:
    """Happy path and edges: a day out of the bookable span is left out, never refused (B7)."""
    assert open_days(ALWAYS, [], requested, BOOKABLE, set()) == expected


def test_open_days_follow_the_windows_and_leave_out_the_held_ones() -> None:
    """Happy path: in date_ranges only the days of its windows; a held day is not open."""
    held = {date(2027, 1, 6), date(2027, 1, 20)}

    days = open_days(
        DATE_RANGES,
        [LATE_DECEMBER, JANUARY],
        (date(2026, 12, 30), date(2027, 1, 31)),
        BOOKABLE,
        held,
    )

    assert days == [
        date(2026, 12, 30),
        date(2026, 12, 31),
        date(2027, 1, 5),
        date(2027, 1, 7),
        date(2027, 1, 8),
        date(2027, 1, 9),
        date(2027, 1, 10),
    ]


@pytest.mark.parametrize(
    ("mode", "windows"),
    [
        pytest.param(ALWAYS, [JANUARY], id="always-with-windows"),
        pytest.param(DATE_RANGES, [], id="date-ranges-without-windows"),
    ],
)
def test_a_malformed_package_has_no_open_day(mode: AvailabilityMode, windows: list[Span]) -> None:
    """Unhappy path: a package only SQL leaves malformed offers no day (ADR-0027)."""
    assert open_days(mode, windows, JANUARY, BOOKABLE, set()) == []


def test_a_lead_time_past_the_horizon_leaves_no_open_day() -> None:
    """Edge case: the first bookable day comes after the last, so nothing is open."""
    bookable = bookable_span(TODAY, 400)

    assert open_days(ALWAYS, [], (TODAY, date(2028, 12, 31)), bookable, set()) == []


# === A lead time leaves the package some day to book (BE-92, ADR-0038) ===


@pytest.mark.parametrize(
    ("mode", "windows", "min_lead_days"),
    [
        pytest.param(ALWAYS, [], 365, id="always-with-the-longest"),
        pytest.param(
            DATE_RANGES,
            [(date(2027, 1, 5), date(2027, 1, 14))],
            30,
            id="a-window-that-ends-on-the-first-bookable-day",
        ),
        pytest.param(
            DATE_RANGES,
            [(HORIZON, HORIZON + timedelta(days=5))],
            365,
            id="a-window-that-starts-on-the-horizon",
        ),
    ],
)
def test_a_lead_time_that_leaves_a_bookable_day_is_accepted(
    mode: AvailabilityMode, windows: list[Span], min_lead_days: int
) -> None:
    """Happy path and edge cases: one bookable day is enough, at either end of the span."""
    check_lead_time(mode, windows, TODAY, min_lead_days)


@pytest.mark.parametrize(
    ("windows", "min_lead_days"),
    [
        pytest.param([(date(2027, 1, 1), date(2027, 1, 5))], 30, id="all-within-the-lead-time"),
        pytest.param(
            [(date(2027, 1, 5), date(2027, 1, 13))], 30, id="ends-a-day-before-the-first-bookable"
        ),
        pytest.param(
            [(HORIZON + timedelta(days=1), HORIZON + timedelta(days=5))],
            1,
            id="all-past-the-horizon",
        ),
        pytest.param([(TODAY, TODAY)], 1, id="only-today"),
    ],
)
def test_a_lead_time_that_leaves_no_bookable_day_is_rejected(
    windows: list[Span], min_lead_days: int
) -> None:
    """Unhappy path: no day the package offers lies between the lead time and the horizon."""
    with pytest.raises(NoBookableDayLeftError):
        check_lead_time(DATE_RANGES, windows, TODAY, min_lead_days)
