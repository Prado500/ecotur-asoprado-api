"""Tests for the current terms and conditions and the public route that serves them (BE-74).

PUBLISHED_TERMS is the table that keeps text and version together (ADR-0037, point 3): a text
changed without its version, or a version changed without its text, fails here.

The fingerprint asserts on a text in Spanish for the end user, which AGENTS §5 forbids. It is a
deliberate exception to that rule; the other one is tests/test_privacy_policy.py (ADR-0040). Its
purpose is that the text never changes without its version.
"""

from hashlib import sha256

from sqlalchemy import String

from app.core.terms import CURRENT_TERMS
from app.models.user import User

# SHA-256 of the text of every version ever served, by version. A new text adds a line; a line
# already here never changes and never leaves: an account may have accepted that version.
PUBLISHED_TERMS = {
    "borrador-1": "0b0044bfb068ef4b4b1a5f23bdfcf4f8d4770275881d0880a66bf6972f74eb79",
    "borrador-2": "91fc5836aeba9ca2b8db5ab51248184eb53e556fef858a675b13dc9dc11238f9",
    "borrador-3": "750667dde52ff138c00e31fc570a326b9791b5ced395e0e715f16fbd184b42bf",
}


def test_the_current_text_is_the_one_its_version_published() -> None:
    """Unhappy path guarded: the text cannot change while its version stays."""
    fingerprint = sha256(CURRENT_TERMS.text.encode()).hexdigest()

    assert PUBLISHED_TERMS.get(CURRENT_TERMS.version) == fingerprint


def test_no_two_versions_share_a_text() -> None:
    """Unhappy path guarded: the version cannot change while its text stays."""
    assert len(set(PUBLISHED_TERMS.values())) == len(PUBLISHED_TERMS)


def test_every_version_fits_the_column_that_stores_it() -> None:
    """Edge case: PostgreSQL refuses a longer value; SQLite, where the suite runs, does not."""
    column_type = User.__table__.c.accepted_terms_version.type

    assert isinstance(column_type, String)
    assert column_type.length is not None
    assert max(map(len, PUBLISHED_TERMS)) <= column_type.length


async def test_the_route_serves_the_current_version_and_text_without_a_token(client) -> None:
    """Happy path: 200 and exactly the two keys, with the text as it is stored in the code."""
    response = await client.get("/usuarios/terminos")

    assert response.status_code == 200
    assert response.json() == {"version": CURRENT_TERMS.version, "text": CURRENT_TERMS.text}
