"""Unit tests of the availability rules of a package (ADR-0027, BE-73).

Pure functions over spans of dates: no database and no request. Today is 15 Dec 2026, the day
of the table David decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from app.core.exceptions import BusinessRuleViolationError
from app.models.service import AvailabilityMode
from app.services import availability_rules
from app.services.availability_rules import Span, check_availability, colombia_today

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
