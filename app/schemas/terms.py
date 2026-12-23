from pydantic import BaseModel


class TermsResponse(BaseModel):
    """Body of GET /usuarios/terminos: the current terms and conditions (BE-74, ADR-0037).

    Declared on BaseModel with no validators: an output DTO never re-applies input rules
    (backlog A9).

    Attributes:
        version: What the registration sends back as accepted_terms_version.
        text: Plain text for the end user, with a blank line between paragraphs.
    """

    version: str
    text: str
