"""Test for the chain of migrations: alembic/versions has exactly one head.

Each migration names the one before it (down_revision). A wrong name leaves two heads, and
``alembic upgrade head`` then fails on deployment; no other test reads the chain (BE-80, R2).
"""

from pathlib import Path

from alembic.script import ScriptDirectory

ALEMBIC = Path(__file__).resolve().parents[1] / "alembic"


def test_the_migrations_have_a_single_head() -> None:
    """Unhappy path guarded: a migration that hangs from the wrong one leaves two heads."""
    heads = ScriptDirectory(str(ALEMBIC)).get_heads()

    assert len(heads) == 1
