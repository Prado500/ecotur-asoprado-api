"""Hierarchical access-control policies for user-account operations."""

from app.core.exceptions import AuthorizationError
from app.models.user import User, UserRole


class UserAccessPolicy:
    """Encapsulates the pure authorization rules governing user-account operations.

    All guarded mutations follow a hierarchical dominance invariant over role
    ranks: an actor may update or delete their own account, while third-party
    operations require a strictly higher rank. Three exceptions on one's own
    account: nobody changes their own role; no actor other than a tourist
    deletes or deactivates it (ADR-0017, ADR-0019), so the number of superadmins
    never drops and only a superadmin retires an admin account; and only a
    superadmin changes its email (ADR-0048), so whoever finds an open session of
    anyone else cannot move the account to their own address. One exception
    between peers: a superadmin may reactivate another superadmin outside the
    recycle bin, sending is_active true and nothing else (ADR-0018).
    Failures are raised as AuthorizationError domain exceptions so the service
    layer remains transport-agnostic. Rules that depend only on the actor's role
    are decided by the HTTP guards, not here (ADR-0012, point 1).
    """

    _ROLE_RANK = {UserRole.tourist: 0, UserRole.admin: 1, UserRole.superadmin: 2}

    def assert_can_delete(self, actor: User, target: User) -> None:
        """Enforces the deletion invariant on a user account.

        The actor must delete their own account or strictly outrank the target.

        No actor other than a tourist deletes their own account (ADR-0017, ADR-0019).

        Args:
            actor (User): The authenticated user attempting the deletion.
            target (User): The account to be deleted.

        Raises:
            AuthorizationError: When the actor neither deletes their own
                account nor outranks the target, or when an actor other than
                a tourist deletes their own account.
        """
        is_self_deletion = actor.cedula == target.cedula
        actor_outranks_target = self._ROLE_RANK[actor.role] > self._ROLE_RANK[target.role]

        if not is_self_deletion and not actor_outranks_target:
            raise AuthorizationError(
                "Privilegios insuficientes o violación de jerarquía. "
                "No tiene autorización para eliminar esta cuenta."
            )

        if is_self_deletion and actor.role != UserRole.tourist:
            raise AuthorizationError(
                "Una cuenta administrativa no puede eliminarse a sí misma. "
                "Solicítelo a un superadministrador."
            )

    def assert_can_update(self, actor: User, target: User, update_dict: dict) -> None:
        """Enforces the invariants of a partial update on a user account.

        The target must be the actor's own account or one of strictly lower rank,
        except a peer superadmin outside the recycle bin when a superadmin sends
        is_active true and nothing else (ADR-0018).
        Fail-safe guards then reject the role key for non-superadmins and on any
        self-update, the is_active key for tourists, is_active set to false
        on their own account by any other actor (ADR-0017, ADR-0019), and another
        email on their own account by anyone but a superadmin (ADR-0048). The role
        guards read the key, not its value: resending the current role is
        rejected too. The last two guards read the value: is_active true on one's
        own account passes, and so does the email it already has, because the
        client's form always sends it.

        Args:
            actor (User): The authenticated user attempting the mutation.
            target (User): The account to be updated.
            update_dict (dict): The set of explicitly provided scalar fields.

        Raises:
            AuthorizationError: When the hierarchical invariant or any
                fail-safe field invariant is violated.
        """
        is_self_update = actor.cedula == target.cedula
        # ADR-0018: a superadmin may reactivate a peer outside the recycle bin, nothing else.
        is_peer_reactivation = (
            actor.role == UserRole.superadmin
            and target.role == UserRole.superadmin
            and target.deleted_at is None
            and set(update_dict) == {"is_active"}
            and update_dict["is_active"] is True
        )

        if (
            not is_self_update
            and not is_peer_reactivation
            and self._ROLE_RANK[actor.role] <= self._ROLE_RANK[target.role]
        ):
            raise AuthorizationError(
                "Violación de jerarquía: No tiene privilegios para modificar a este usuario."
            )

        if "role" in update_dict and actor.role != UserRole.superadmin:
            raise AuthorizationError(
                "Violación de jerarquía: Solo un superadministrador puede modificar roles."
            )

        if is_self_update and "role" in update_dict:
            raise AuthorizationError("Violación de jerarquía: No puede modificar su propio rol.")

        if "is_active" in update_dict and actor.role == UserRole.tourist:
            raise AuthorizationError(
                "Privilegios insuficientes. "
                "No tiene permisos para modificar el estado de la cuenta."
            )

        if (
            is_self_update
            and actor.role != UserRole.tourist
            and update_dict.get("is_active") is False
        ):
            raise AuthorizationError(
                "Una cuenta administrativa no puede desactivarse a sí misma. "
                "Solicítelo a un superadministrador."
            )

        if (
            is_self_update
            and actor.role != UserRole.superadmin
            and "email" in update_dict
            and update_dict["email"] != target.email
        ):
            if actor.role == UserRole.tourist:
                raise AuthorizationError(
                    "No puede cambiar el correo de su cuenta desde la aplicación. "
                    "Pídaselo a ASOPRADO: atencionalciudadanoasoprado@gmail.com."
                )
            raise AuthorizationError(
                "No puede cambiar su propio correo. Solicítelo a un superadministrador."
            )

    def assert_can_recover(self, actor: User, target: User) -> None:
        """Enforces recovery precedence over soft-deleted accounts.

        Standard admins cannot restore accounts of equal or higher tier.

        Args:
            actor (User): The authenticated administrator executing the recovery.
            target (User): The soft-deleted account to be restored.

        Raises:
            AuthorizationError: When a standard admin attempts to recover an
                admin or superadmin account.
        """
        if actor.role == UserRole.admin and target.role in [UserRole.admin, UserRole.superadmin]:
            raise AuthorizationError(
                "Violación de jerarquía: No tiene autorización para recuperar esta cuenta."
            )

    def visible_roles(self, viewer_role: UserRole) -> frozenset[UserRole]:
        """Says which roles a viewer finds in the account listings.

        A superadmin lists every role. Anyone else lists only the roles they strictly
        outrank, so an admin finds tourists: no other admin, and not their own account
        (ADR-0039).

        Args:
            viewer_role (UserRole): Role of the authenticated actor requesting
                the listing.

        Returns:
            frozenset[UserRole]: The visible roles; empty for a tourist, whom the
                HTTP guard rejects before any listing.
        """
        if viewer_role == UserRole.superadmin:
            return frozenset(UserRole)

        viewer_rank = self._ROLE_RANK[viewer_role]
        return frozenset(role for role, rank in self._ROLE_RANK.items() if rank < viewer_rank)

    def roles_visible_in_audit(self, viewer_role: UserRole) -> frozenset[UserRole] | None:
        """Says whose account changes a viewer reads in the audit trail.

        It limits only the rows about an account (entity_name "User"), by the current role
        of that account; the rows about anything else are visible to whoever reads the
        trail (ADR-0041). A superadmin has no limit, which is not the same as every role: a
        row can name a cedula with no account, and only they see it.

        Args:
            viewer_role (UserRole): Role of the authenticated actor reading the trail.

        Returns:
            frozenset[UserRole] | None: None for a superadmin, who reads every row; for
                anyone else, the roles they find in the account listings (visible_roles).
        """
        if viewer_role == UserRole.superadmin:
            return None

        return self.visible_roles(viewer_role)
