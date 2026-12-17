"""Unit tests for JWT generation, validation, and configuration."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from pydantic import ValidationError

from app.auth.tokens import (
    JWT_ALGORITHM,
    JWT_AUDIENCE,
    JWT_ISSUER,
    TokenConfigurationError,
    create_access_token,
    decode_access_token,
)
from app.config import Settings


@pytest.fixture
def valid_claims():
    """Create valid signed-token claims for negative tests."""

    now = datetime.now(timezone.utc)

    return {
        "sub": "42",
        "iat": now,
        "exp": now + timedelta(minutes=30),
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
    }


def test_create_and_decode_access_token(jwt_settings):
    token = create_access_token(42)
    assert decode_access_token(token) == 42

    claims = jwt.decode(
        token,
        jwt_settings.jwt_secret_key.get_secret_value(),
        algorithms=[JWT_ALGORITHM],
        issuer=JWT_ISSUER,
        audience=JWT_AUDIENCE,
    )

    assert claims["sub"] == "42"
    assert claims["exp"] - claims["iat"] == 30 * 60
    assert set(claims) == {"sub", "iat", "exp", "iss", "aud"}


@pytest.mark.parametrize("subject", ["0", "-1", "abc", "01", "2147483648", 42])
def test_invalid_token_subject(jwt_settings, valid_claims, subject):
    valid_claims["sub"] = subject
    token = jwt.encode(
        valid_claims,
        jwt_settings.jwt_secret_key.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


@pytest.mark.parametrize("claim", ["sub", "iat", "exp", "iss", "aud"])
def test_missing_required_claim(jwt_settings, valid_claims, claim):
    valid_claims.pop(claim)
    token = jwt.encode(
        valid_claims,
        jwt_settings.jwt_secret_key.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


@pytest.mark.parametrize(
    "claim, value",
    [
        ("iss", "different-issuer"),
        ("aud", "different-audience"),
        ("exp", 0),
    ],
)
def test_invalid_claim(jwt_settings, valid_claims, claim, value):
    valid_claims[claim] = value
    token = jwt.encode(
        valid_claims,
        jwt_settings.jwt_secret_key.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_invalid_signature(jwt_settings, valid_claims):
    token = jwt.encode(valid_claims, "b" * 64, algorithm=JWT_ALGORITHM)

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_reject_unexpected_algorithm(jwt_settings, valid_claims):
    token = jwt.encode(
        valid_claims,
        jwt_settings.jwt_secret_key.get_secret_value(),
        algorithm="HS384",
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_malformed_token(jwt_settings):
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid.token")


def test_missing_signing_key(jwt_settings):
    jwt_settings.jwt_secret_key = None

    with pytest.raises(TokenConfigurationError):
        create_access_token(42)

    with pytest.raises(TokenConfigurationError):
        decode_access_token("any-token")


@pytest.mark.parametrize(
    "kwargs",
    [
        {"jwt_secret_key": "too-short"},
        {"jwt_expiration_minutes": 0},
        {"jwt_expiration_minutes": 1441},
    ],
)
def test_invalid_jwt_configuration(kwargs):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, db_password="test-password", **kwargs)


def test_valid_jwt_configuration():
    settings = Settings(
        _env_file=None,
        db_password="test-password",
        jwt_secret_key="a" * 64,
        jwt_expiration_minutes=15,
    )

    assert settings.jwt_secret_key.get_secret_value() == "a" * 64
    assert settings.jwt_expiration_minutes == 15
