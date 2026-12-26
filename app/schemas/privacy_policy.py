from pydantic import BaseModel


class PrivacyPolicyResponse(BaseModel):
    """Body of GET /usuarios/politica-de-datos: the current personal data policy (BE-98, ADR-0040).

    Declared on BaseModel with no validators: an output DTO never re-applies input rules
    (backlog A9).

    Attributes:
        version: What the registration sends back as accepted_privacy_policy_version.
        text: Plain text for the end user, with a blank line between paragraphs.
    """

    version: str
    text: str
