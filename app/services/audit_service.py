from collections.abc import Collection, Mapping
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

from pydantic import TypeAdapter

from app.models.audit import AuditAction, AuditedEntity, AuditLog
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.schemas.audit import AuditHistoryQuery
from app.services.availability_rules import COLOMBIA_TZ
from app.services.user_access_policy import UserAccessPolicy

# Dumps any column or validated value to its JSON form: Decimal and enum members become text.
_JSON_VALUE: TypeAdapter[Any] = TypeAdapter(Any)

SYSTEM_ACTOR = "system"
"""Author of an audit row that no person caused, such as a reservation that expired (ADR-0028).

A cedula is digits only, so no account's cedula can be this text.
"""


def audit_value(value: Any) -> Any:
    """Returns a value in the JSON form an audit row stores.

    Decimal and enum members become text, as model_dump(mode="json") wrote them before
    (ADR-0021).

    Args:
        value: A stored column value or a validated field value.

    Returns:
        The same value, ready for the JSON column of the audit row.
    """
    return _JSON_VALUE.dump_python(value, mode="json")


def changed_fields(entity: object, new_values: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Returns the fields whose validated value differs from the stored one, as old and new.

    Compares Python values, not their text: Decimal("50000") equals the stored
    Decimal("50000.00"), and a value the schema normalizes to what is stored is no change
    (ADR-0021). Runs after the access policy, which decides on the keys sent, and before
    any setattr, which would overwrite the old value.

    Args:
        entity: The ORM row as it is stored.
        new_values: The validated values sent, keyed by attribute name.

    Returns:
        {field: {"old": ..., "new": ...}} in JSON form for each field that changes; empty
        when nothing does.
    """
    return {
        field: {"old": audit_value(getattr(entity, field)), "new": audit_value(value)}
        for field, value in new_values.items()
        if getattr(entity, field) != value
    }


def _midnight_in_colombia(day: date) -> datetime:
    """Returns the first instant of a day in Colombia, in UTC.

    Args:
        day: A calendar date in Colombia.

    Returns:
        Its midnight in Bogotá, in UTC, the zone every stored instant is in.
    """
    return datetime.combine(day, time.min, COLOMBIA_TZ).astimezone(UTC)


def _day_bounds(first: date | None, last: date | None) -> tuple[datetime | None, datetime | None]:
    """Turns a range of days in Colombia into instants in UTC: [since, before).

    A missing day is no bound. Neither is date.max as the last day: no day follows it, and
    nothing can be stored after it (ADR-0041).

    Args:
        first: The first day, included.
        last: The last day, included.

    Returns:
        The first instant, included, and the instant the range ends, excluded.
    """
    since = None if first is None else _midnight_in_colombia(first)
    before = (
        None
        if last is None or last == date.max
        else _midnight_in_colombia(last + timedelta(days=1))
    )
    return since, before


class AuditService:
    """Encapsulates business logic, rules, and operational logic of the Audit Trail ecosystem."""

    def __init__(
        self,
        audit_repo: AuditRepository,
        user_access_policy: UserAccessPolicy | None = None,
    ) -> None:
        """Keeps the repository and the policy that says what each viewer reads.

        Args:
            audit_repo: The repository of the audit rows.
            user_access_policy: The access policy. Only reading the trail uses it, so the
                sites that only write rows pass none and the service takes its own, which has
                no state and no configuration.
        """
        self.audit_repo = audit_repo
        self.user_access_policy = user_access_policy or UserAccessPolicy()

    async def log_transaction(
        self,
        entity_name: str,
        entity_id: str,
        action: AuditAction,
        performed_by: str,
        changes: dict[str, Any] | None = None,
    ) -> AuditLog:
        """Registers a structural or state mutation inside the system.

        This method is intended to be invoked internally by other domain services
        (e.g., UserService, TouristServicesService) whenever a write operation occurs.
        """
        new_log = AuditLog(
            entity_name=entity_name,
            entity_id=entity_id,
            action=action,
            changes=changes,
            performed_by=performed_by,
        )
        return await self.audit_repo.create_audit_log(new_log)

    def stage_transaction(
        self,
        entity_name: str,
        entity_id: str,
        action: AuditAction,
        performed_by: str,
        changes: dict[str, Any] | None = None,
    ) -> AuditLog:
        """Adds an audit row to the caller's open transaction, which the caller commits.

        For the services that end their own transaction with a UnitOfWork (ADR-0030), so the
        row is stored with the writes it describes, or not at all. log_transaction commits on
        its own, and keeps doing so for the code that predates ADR-0030 (backlog A3).

        Args:
            entity_name: Class name of the entity, e.g. "Reservation".
            entity_id: Identifier of the entity, as text.
            action: What happened to it.
            performed_by: The cedula of the person who acted, or SYSTEM_ACTOR.
            changes: What the row records (ADR-0021); None for no detail.

        Returns:
            The row, added to the session and not yet stored.
        """
        new_log = AuditLog(
            entity_name=entity_name,
            entity_id=entity_id,
            action=action,
            changes=changes,
            performed_by=performed_by,
        )
        self.audit_repo.add_audit_log(new_log)
        return new_log

    async def retrieve_audit_history(
        self, current_user: User, query: AuditHistoryQuery
    ) -> list[AuditLog]:
        """Retrieves one page of the audit history the viewer may see, newest first.

        The days asked for are days in Colombia, both ends included (ADR-0041).

        Who may read it is decided before this call, by the admin guard of the audit
        router (ADR-0012, point 1). Which rows they see depends on the data, so the access
        policy decides it: an admin does not see the changes to administrative accounts,
        their own included (ADR-0041).

        Args:
            current_user (User): The authenticated viewer.
            query (AuditHistoryQuery): The filters and the page.

        Returns:
            List[AuditLog]: A collection of the requested audit logs.
        """
        since, before = _day_bounds(query.date_from, query.date_to)
        return await self.audit_repo.get_all_audit_logs(
            account_roles=self.user_access_policy.roles_visible_in_audit(current_user.role),
            limit=query.limit,
            offset=query.offset,
            entity_name=query.entity_name,
            entity_id=query.entity_id,
            performed_by=query.performed_by,
            action=query.action,
            since=since,
            before=before,
        )

    async def trail_of(
        self, viewer: User, elements: Mapping[AuditedEntity, Collection[str]]
    ) -> list[AuditLog]:
        """Retrieves every change of a set of elements that the viewer may see, oldest first.

        What each role sees is the rule of retrieve_audit_history, asked to the same policy
        (ADR-0041).

        Args:
            viewer: The authenticated account that reads.
            elements: The ids to look for, as text, under the type of each.

        Returns:
            The rows of those elements, by timestamp and then id; empty if there are none.
        """
        return await self.audit_repo.list_of_elements(
            elements,
            account_roles=self.user_access_policy.roles_visible_in_audit(viewer.role),
        )
