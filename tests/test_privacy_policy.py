"""Tests for the current personal data policy and the public route that serves it (BE-98).

PUBLISHED_POLICIES is the table that keeps text and version together (ADR-0040, point 2): a text
changed without its version, or a version changed without its text, fails here.

The fingerprint asserts on a text in Spanish for the end user, which AGENTS §5 forbids. It is a
deliberate exception to that rule, the second one after tests/test_terms.py and for the same
reason: its purpose is that the text never changes without its version.
"""

from hashlib import sha256

from sqlalchemy import String

from app.core.privacy_policy import CURRENT_PRIVACY_POLICY
from app.models.user import User

# SHA-256 of the text of every version ever served, by version. A new text adds a line; a line
# already here never changes and never leaves: an account may have accepted that version.
PUBLISHED_POLICIES = {
    "borrador-1": "a0a2200f3c3a00a98481cea74f14fc7f6790f214b108318c5f6bb6a49ce35480",
    "borrador-2": "a5a6ebab0dcb600b2219086e68ec66c52c279d8e880da266b24ca4c7925ad4cb",
    "borrador-3": "9298bd1a650c5aad8f2172021fe77da36dfacb9a82480ff73cc9c552ad6f2c2f",
    "borrador-4": "2703e904a139403c99cc9f0760b8a53e23d2bbaa38f5ef8d24d7777dc6580d1c",
}


def test_the_current_text_is_the_one_its_version_published() -> None:
    """Unhappy path guarded: the text cannot change while its version stays."""
    fingerprint = sha256(CURRENT_PRIVACY_POLICY.text.encode()).hexdigest()

    assert PUBLISHED_POLICIES.get(CURRENT_PRIVACY_POLICY.version) == fingerprint


def test_no_two_versions_share_a_text() -> None:
    """Unhappy path guarded: the version cannot change while its text stays."""
    assert len(set(PUBLISHED_POLICIES.values())) == len(PUBLISHED_POLICIES)


def test_every_version_fits_the_column_that_stores_it() -> None:
    """Edge case: PostgreSQL refuses a longer value; SQLite, where the suite runs, does not."""
    column_type = User.__table__.c.accepted_privacy_policy_version.type

    assert isinstance(column_type, String)
    assert column_type.length is not None
    assert max(map(len, PUBLISHED_POLICIES)) <= column_type.length


async def test_the_route_serves_the_current_version_and_text_without_a_token(client) -> None:
    """Happy path: 200 and exactly the two keys, with the text as it is stored in the code."""
    response = await client.get("/usuarios/politica-de-datos")

    assert response.status_code == 200
    assert response.json() == {
        "version": CURRENT_PRIVACY_POLICY.version,
        "text": CURRENT_PRIVACY_POLICY.text,
    }
