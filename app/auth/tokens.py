"""JWT access tokens and authenticated-user dependency."""

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_db, get_user_by_id
from app.config import get_settings
from app.models import User


logger = logging.getLogger(__name__)

JWT_ALGORITHM = "HS256"
JWT_ISSUER = "python-calculator-api"
JWT_AUDIENCE = "python-calculator-api"
MAX_USER_ID = 2_147_483_647

bearer_scheme = HTTPBearer(
    bearerFormat="JWT",
    auto_error=False
)


class TokenConfigurationError(ValueError):
    """Raised when no signing key is configured."""


def get_signing_key() -> str:
    """Return the configured key without logging or exposing it."""

    secret = get_settings().jwt_secret_key

    if secret is None:
        raise TokenConfigurationError("JWT signing key is not configured")

    return secret.get_secret_value()


def create_access_token(user_id: int) -> str:
    """Create a short-lived, signed token containing the user's ID."""

    key = get_signing_key()
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=get_settings().jwt_expiration_minutes
        ),
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
    }

    return jwt.encode(payload, key, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> int:
    """Verify the token and return a valid PostgreSQL integer user ID."""

    payload = jwt.decode(
        token,
        get_signing_key(),
        algorithms=[JWT_ALGORITHM],
        issuer=JWT_ISSUER,
        audience=JWT_AUDIENCE,
        options={
            "require": ["sub", "iat", "exp", "iss", "aud"],
        },
    )

    subject = payload["sub"]

    if not re.fullmatch(r"[1-9][0-9]{0,9}", subject):
        raise jwt.InvalidTokenError("Invalid token subject")

    user_id = int(subject)

    if user_id > MAX_USER_ID:
        raise jwt.InvalidTokenError("Invalid token subject")

    return user_id


def unauthorized() -> HTTPException:
    """Return a generic error without disclosing authentication details."""

    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"}
    )


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme)
    ],
    db: Annotated[Session, Depends(get_db)]
) -> User:
    """Resolve an authenticated user from a verified bearer token."""

    if credentials is None:
        raise unauthorized()

    try:
        user_id = decode_access_token(credentials.credentials)

    except jwt.InvalidTokenError:
        raise unauthorized() from None

    except TokenConfigurationError:
        logger.error("Authentication token configuration unavailable")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication unavailable"
        ) from None

    try:
        user = get_user_by_id(db, user_id)

    except SQLAlchemyError:
        logger.error("Authenticated user lookup failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve authenticated user"
        ) from None

    if user is None:
        raise unauthorized()

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
