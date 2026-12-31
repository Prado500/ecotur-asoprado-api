import hashlib
import hmac
from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.core.config import get_settings

"""
   HASH FACTORY
"""


def get_password_hash(password: str) -> str:
    """Performs the following operations using the given user password.

    1. Turns the string into bytes.
    2. Automatically generates the salt.
    3. Hashes and includes the salt to the hash. Then, it returns the decoded and salted password
       hash to be stored in the database.

    """
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password=pwd_bytes, salt=salt)

    return hashed_password.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compares the raw password string against the hashed password.

    Bcrypt turns into bytes both the raw password entry and the hashed db password string
    in order to:

    1. Identify and extract the salt out of the db hashed password.
    2. Hash the raw entry using the retrieved salt.
    3. Compare if both  hashes match mathematically and return True if so,and false otherwise.
    """
    password_byte_enc = plain_password.encode("utf-8")
    hashed_password_bytes = hashed_password.encode("utf-8")

    return bcrypt.checkpw(password=password_byte_enc, hashed_password=hashed_password_bytes)


"""
    TOKEN FACTORY
"""

# Value of the scope claim of each token kind. The values travel in tokens already issued:
# changing one invalidates them.
ACCESS_TOKEN_SCOPE = "access"
EMAIL_VERIFICATION_SCOPE = "email_verification"
PASSWORD_RESET_SCOPE = "password_reset"

# Claim that carries the password mark. Renaming it closes every open session.
PASSWORD_MARK_CLAIM = "pwd"

# Goes before the hash, so that a mark is never the signature of a token: both use the same key.
_PASSWORD_MARK_PREFIX = "password-mark:"


def password_mark(password_hash: str, secret_key: str) -> str:
    """Derives from the stored password the mark that ties a token to it (ADR-0048).

    A token carries the mark, and whoever receives it compares that mark with the one of the
    account. Every saved hash has its own salt, so saving a password changes the mark, even if
    the password is the same, and every token issued before stops working. The mark is an HMAC
    with the application key: anyone can read a token, and the hash cannot be worked out from
    the mark. This is the only place that calculates it.

    Args:
        password_hash (str): The hash stored in the account.
        secret_key (str): The application key, the one that signs the tokens.

    Returns:
        str: The mark, as hexadecimal text.
    """
    message = f"{_PASSWORD_MARK_PREFIX}{password_hash}"
    return hmac.new(secret_key.encode(), message.encode(), hashlib.sha256).hexdigest()


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Generates a signed JWT token with an expiration date.

    It's given a payload (e.g. {"sub": "manuel_ortigoza", "role": "tourist"}), then
    checks weather there is a given parameter for the token lifespan and includes
    the expiration date within the payload. Afterward it produces the cryptographic
    signature using the secret key and algorithm of the application settings.

    The scope claim is always ACCESS_TOKEN_SCOPE, over any scope in data: no caller
    chooses it, as create_verification_token fixes its own.

    Args:
        data (dict): Claims to sign; copied, never mutated. A scope in it is replaced.
        expires_delta (timedelta | None): Token lifespan. When missing, the settings'
            access_token_expire_minutes applies.

    Returns:
        str: The encoded and signed JWT.
    """
    settings = get_settings()
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)

    to_encode.update({"scope": ACCESS_TOKEN_SCOPE, "exp": expire})

    encoded_jwt = jwt.encode(
        payload=to_encode, key=settings.jwt_secret_key, algorithm=settings.algorithm
    )

    return encoded_jwt


def create_verification_token(email: str) -> str:
    """Generates the JWT of the email-verification link.

    There is a specific scope within the token's payload to prevent its usage as a
    general authorization token. Its lifespan is the settings'
    verification_token_expire_minutes. It carries no identifier and is never stored,
    so nothing consumes it: the link changes an account once because
    verify_email_account fills the account's email_verified_at mark (ADR-0022).

    Args:
        email (str): Address of the account to verify; becomes the sub claim.

    Returns:
        str: The encoded and signed verification JWT.
    """
    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(minutes=settings.verification_token_expire_minutes)

    to_encode = {"sub": email, "scope": EMAIL_VERIFICATION_SCOPE, "exp": expire}

    encoded_jwt = jwt.encode(
        payload=to_encode, key=settings.jwt_secret_key, algorithm=settings.algorithm
    )

    return encoded_jwt


def create_password_reset_token(email: str, password_hash: str) -> str:
    """Generates the JWT of the link that replaces a forgotten password (ADR-0048).

    Its own scope keeps it from opening a session or verifying an email. Its lifespan is the
    settings' password_reset_token_expire_minutes. It is never stored: it carries the mark of
    the current password, so using it once ends it, and any other pending link with it.

    Args:
        email (str): Address of the account; becomes the sub claim.
        password_hash (str): The hash stored in the account when the link is issued.

    Returns:
        str: The encoded and signed JWT.
    """
    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(minutes=settings.password_reset_token_expire_minutes)

    to_encode = {
        "sub": email,
        "scope": PASSWORD_RESET_SCOPE,
        PASSWORD_MARK_CLAIM: password_mark(password_hash, settings.jwt_secret_key),
        "exp": expire,
    }

    return jwt.encode(payload=to_encode, key=settings.jwt_secret_key, algorithm=settings.algorithm)
