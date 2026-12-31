"""Domain-level exceptions raised by the service layer and translated by global handlers."""


class DomainError(Exception):
    """Base class for every domain-level failure raised by the service layer.

    Carries a single human-readable detail so global handlers can expose it to
    API consumers, while transport semantics (HTTP status codes) remain the
    sole responsibility of the adapter layer.

    Attributes:
        detail (str): Human-readable explanation of the domain failure.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        self.detail = detail
        super().__init__(detail)


class AuthorizationError(DomainError):
    """Signals that an actor attempted a guarded operation without privileges.

    Raised exclusively by access-control policies so the service layer stays
    decoupled from the transport framework (FastAPI). A global exception
    handler maps this error to an HTTP 403 Forbidden response.

    Attributes:
        detail (str): Human-readable explanation of the authorization failure.
    """

    def __init__(
        self, detail: str = "No tiene los privilegios suficientes para realizar esta acción."
    ):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer. Defaults to a
                generic forbidden-access message.
        """
        super().__init__(detail)


class NotFoundError(DomainError):
    """Signals that a required business entity does not exist or was removed.

    Raised by services before any authorization or mutation takes place, so
    existence checks (HTTP 404) always dominate privilege checks (HTTP 403).

    Attributes:
        detail (str): Human-readable explanation of the missing entity.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class AlreadyExistsError(DomainError):
    """Signals that a uniqueness constraint was violated by the operation.

    Typical case: an email or cedula that is already registered.

    Raised by services whenever a duplicate entity is detected before
    persistence. The global handler maps it to an HTTP 400 Bad Request.

    Attributes:
        detail (str): Human-readable explanation of the duplicate entity.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class InvalidCredentialsError(DomainError):
    """Signals that an authentication attempt failed.

    Causes: unknown email or password mismatch.

    Raised by the authentication business rule. The global handler maps it to
    an HTTP 401 Unauthorized response carrying the Bearer challenge header.

    Attributes:
        detail (str): Human-readable explanation of the authentication failure.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class AccountNotActiveError(DomainError):
    """Signals that an authentication attempt targeted an inactive account.

    The account is pending email verification or otherwise inactive.

    Raised by the authentication business rule after credentials were accepted.
    The global handler maps it to an HTTP 403 Forbidden response.

    Attributes:
        detail (str): Human-readable explanation of the inactive account.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class InvalidVerificationTokenError(DomainError):
    """Signals that an email-verification token is invalid, expired or mis-scoped.

    Raised by the email verification business rule for any token defect that
    prevents account activation. The global handler maps it to an HTTP 400
    Bad Request response.

    Attributes:
        detail (str): Human-readable explanation of the token defect.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class InvalidPasswordResetTokenError(DomainError):
    """Signals that a link to replace a forgotten password does not work (BE-110, ADR-0048).

    Raised for an expired, a used and a false link alike, with one same detail, so the answer
    does not tell whether the account exists. The global handler maps it to an HTTP 400 Bad
    Request response, never to a 401: the client ends its session on a 401.

    Attributes:
        detail (str): Human-readable explanation of the refused link.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class BusinessRuleViolationError(DomainError):
    """Signals that an operation violates an explicit business rule.

    No persistence failure is involved (e.g. exceeding the per-package image
    ceiling or recovering a package that is not in the trash).

    Raised by services whenever a state transition is rejected by policy. The
    global handler maps it to an HTTP 400 Bad Request response.

    Attributes:
        detail (str): Human-readable explanation of the violated rule.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class StorageUnavailableError(DomainError):
    """Signals that the object-storage backend (Azure CDN) is unavailable.

    The backend is unreachable or failed while processing an operation.

    Raised by services when the storage adapter reports any operational
    failure. The global handler maps it to an HTTP 503 Service Unavailable
    response.

    Attributes:
        detail (str): Human-readable explanation of the storage outage.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class UnsupportedMediaTypeError(DomainError):
    """Signals that an uploaded file is not an image.

    Raised by the storage adapter before any CDN I/O takes place. The global
    handler maps it to an HTTP 415 Unsupported Media Type response.

    Attributes:
        detail (str): Human-readable explanation of the rejected media type.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class PackageNotBookableError(DomainError):
    """Signals that a package cannot be booked on the requested date as it stands.

    Raised when the package is inactive, does not offer the date, or is malformed (date_ranges
    without windows, always with windows). The answer depends on the package's state, not on
    what was sent, so the global handler maps it to an HTTP 409 Conflict response (ADR-0029).
    A package in the recycle bin is not found instead (NotFoundError), as an unknown id is.

    Attributes:
        detail (str): Human-readable explanation of why the package cannot be booked.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class PackageNotActiveError(DomainError):
    """Signals that a view was reported for a package that is inactive (BE-96).

    Only an active package counts views (ADR-0044). The answer depends on the package's state,
    not on what was sent, so the global handler maps it to an HTTP 409 Conflict response
    (ADR-0029). It is not PackageNotBookableError, because nobody is booking anything. A package
    in the recycle bin is not found instead (NotFoundError), as an unknown id is.

    Attributes:
        detail (str): Human-readable explanation of why the view does not count.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class NoBookableDayLeftError(DomainError):
    """Signals that a lead time would leave a package with no bookable day (BE-92).

    Raised when creating or updating a package sets a lead time with which it offers no day
    that can be booked. The answer depends on today and on the dates of the package, so the
    global handler maps it to an HTTP 409 Conflict response (ADR-0029, ADR-0038). It is not
    PackageNotBookableError, which refuses to book one date.

    Attributes:
        detail (str): Human-readable explanation of the refused lead time.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class DateAlreadyReservedError(DomainError):
    """Signals that a live reservation already holds the package on the requested date.

    Raised when the partial unique index of ADR-0002 refuses the reservation. The detail never
    names who holds the date. The global handler maps it to an HTTP 409 Conflict response.

    Attributes:
        detail (str): Human-readable explanation of the taken date.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class PendingReservationExistsError(DomainError):
    """Signals that the tourist already holds an unpaid reservation that has not expired.

    A tourist has at most one at a time, in the whole platform (ADR-0028); the partial unique
    index uq_reservation_one_pending_per_user enforces it. The global handler maps it to an
    HTTP 409 Conflict response.

    Attributes:
        detail (str): Human-readable explanation of the pending reservation.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class UnpaidReservationsCooldownError(DomainError):
    """Signals that the tourist let too many reservations expire unpaid in the recent window.

    The limit and the window are settings (ADR-0013, ADR-0028). The global handler maps it to
    an HTTP 409 Conflict response.

    Attributes:
        detail (str): Human-readable explanation of the wait.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class ReservationNotPayableError(DomainError):
    """Signals that a reservation cannot be paid as it stands (BE-16, ADR-0034).

    Raised when a tourist starts a payment of a reservation that is paid, cancelled, or whose
    payment window ended, even while the column still says pending (ADR-0028, point 7); or
    whose package is inactive, in the recycle bin, or no longer offers the reservation's date.
    The answer depends on the state, not on what was sent, so the global handler maps it to an
    HTTP 409 Conflict response (ADR-0029).

    Attributes:
        detail (str): Human-readable explanation of why the reservation cannot be paid.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class CancellationConflictError(DomainError):
    """Signals that a cancellation or its refund cannot proceed as the reservation stands (BE-72).

    Raised when a tourist cancels a reservation that is no longer live or whose day has come,
    or with an amount that is not the current one any more; and when an admin marks as done a
    refund that is not owed or is already done (ADR-0047). The answer depends on the state, not
    on what was sent, so the global handler maps it to an HTTP 409 Conflict response (ADR-0029).

    Attributes:
        detail (str): Human-readable explanation of the conflict.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class InvalidPaymentEventError(DomainError):
    """Signals that a payment event was not signed by the gateway, or cannot be read.

    Raised by a payment gateway adapter when the signature of an event does not match the
    secret, or when its body is not an event the adapter knows. The answer depends on what was
    sent, so the global handler maps it to an HTTP 400 Bad Request response (ADR-0029), and
    nothing is written (ADR-0034).

    Attributes:
        detail (str): Human-readable explanation of the refused event.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class TermsVersionNotCurrentError(DomainError):
    """Signals that a registration accepts terms that are not the current ones (BE-74).

    The same request is valid while its version is the current one, so the answer depends on
    the state and not on what was sent: the global handler maps it to an HTTP 409 Conflict
    response (ADR-0029, ADR-0037), and no account is created.

    Attributes:
        detail (str): Human-readable explanation of the refused version.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class PrivacyPolicyVersionNotCurrentError(DomainError):
    """Signals that a registration accepts a data policy that is not the current one (BE-98).

    Kept apart from TermsVersionNotCurrentError so the detail says which text changed. The same
    request is valid while its version is the current one, so the answer depends on the state
    and not on what was sent: the global handler maps it to an HTTP 409 Conflict response
    (ADR-0029, ADR-0040), and no account is created.

    Attributes:
        detail (str): Human-readable explanation of the refused version.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)


class InvalidImageUrlError(DomainError):
    """Signals that an image URL is not an acceptable blob of the own storage account.

    Raised when a URL is foreign to the CDN, has the wrong container, or points
    to a blob that does not exist. The global handler maps it to an HTTP 400
    Bad Request response.

    Attributes:
        detail (str): Human-readable explanation of the rejected URL.
    """

    def __init__(self, detail: str):
        """Initializes the error with a human-readable failure explanation.

        Args:
            detail (str): Reason exposed to the API consumer.
        """
        super().__init__(detail)
