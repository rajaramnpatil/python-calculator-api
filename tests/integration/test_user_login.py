"""API tests for login and bearer authentication."""

from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_db
from app.auth.tokens import create_access_token
from app.models import User
from main import app


@pytest.fixture
def auth_db():
    """Provide a mocked session for API error-path testing."""

    return MagicMock(spec=Session)


@pytest.fixture
def auth_user():
    """Return a user with only public fields eligible for serialization."""

    return User(
        id=42,
        username="login_test_user",
        email="login@example.com",
        password_hash="test-hash-never-returned",
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture
def auth_client(auth_db, jwt_settings):
    """Use the real routes and token code with a mocked database."""

    app.dependency_overrides[get_db] = lambda: auth_db

    try:
        with (
            patch("main.initialize_database"),
            patch("main.get_engine"),
            patch("main.get_settings") as settings,
        ):
            settings.return_value.log_level = "INFO"

            with TestClient(app) as client:
                yield client

    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def login_payload():
    return {"username": "login_test_user", "password": "DemoPassword123!"}


def test_login_success(auth_client, auth_user, login_payload, auth_db):
    with patch(
        "app.routes.users.authenticate_user",
        return_value=auth_user,
    ) as authenticate:
        response = auth_client.post("/users/login", json=login_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]
    assert data["user"]["id"] == auth_user.id
    assert set(data["user"]) == {"id", "username", "email", "created_at"}
    assert auth_user.password_hash not in response.text
    assert login_payload["password"] not in response.text
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["Pragma"] == "no-cache"

    authenticate.assert_called_once_with(
        auth_db, login_payload["username"], login_payload["password"]
    )

    auth_db.get.return_value = auth_user
    profile = auth_client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )

    assert profile.status_code == 200
    assert profile.json() == data["user"]
    auth_db.get.assert_called_once_with(User, auth_user.id)


def test_login_invalid_credentials(auth_client, login_payload):
    with patch("app.routes.users.authenticate_user", return_value=None):
        response = auth_client.post("/users/login", json=login_payload)

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}


def test_login_database_error(auth_client, login_payload):
    with patch(
        "app.routes.users.authenticate_user",
        side_effect=SQLAlchemyError("Private database information"),
    ):
        response = auth_client.post("/users/login", json=login_payload)

    assert response.status_code == 500
    assert response.json() == {"detail": "Unable to verify credentials"}
    assert "Private database information" not in response.text


@pytest.mark.parametrize(
    "payload",
    [
        {"username": "ab", "password": "DemoPassword123!"},
        {"username": "login_test_user"},
        {"username": "login_test_user", "password": "x" * 73},
        {"username": "login_test_user", "password": ""},
        {"username": "login_test_user", "password": "DemoPassword123!", "id": 42},
    ],
)
def test_login_invalid_payload(auth_client, payload):
    with patch("app.routes.users.authenticate_user") as authenticate:
        response = auth_client.post("/users/login", json=payload)

    assert response.status_code == 422
    authenticate.assert_not_called()

    for error in response.json()["detail"]:
        assert set(error) == {"loc", "msg", "type"}


def test_login_missing_signing_key(
    auth_client, auth_user, login_payload, jwt_settings
):
    jwt_settings.jwt_secret_key = None

    with patch("app.routes.users.authenticate_user", return_value=auth_user):
        response = auth_client.post("/users/login", json=login_payload)

    assert response.status_code == 503
    assert response.json() == {"detail": "Authentication unavailable"}


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic abc"},
        {"Authorization": "Bearer invalid.token"},
    ],
)
def test_profile_missing_or_invalid_token(auth_client, auth_db, headers):
    response = auth_client.get("/users/me", headers=headers)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Invalid or missing access token"}
    auth_db.get.assert_not_called()


def test_profile_missing_signing_key(auth_client, jwt_settings, auth_db):
    token = create_access_token(42)
    jwt_settings.jwt_secret_key = None

    response = auth_client.get(
        "/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Authentication unavailable"}
    auth_db.get.assert_not_called()


def test_profile_unknown_user(auth_client, auth_db):
    auth_db.get.return_value = None
    token = create_access_token(42)

    response = auth_client.get(
        "/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_profile_database_error(auth_client, auth_db):
    auth_db.get.side_effect = SQLAlchemyError("Private database information")
    token = create_access_token(42)

    response = auth_client.get(
        "/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 500
    assert response.json() == {"detail": "Unable to retrieve authenticated user"}
    assert "Private database information" not in response.text


def test_authentication_openapi(auth_client):
    document = auth_client.get("/openapi.json").json()
    login = document["paths"]["/users/login"]["post"]
    profile = document["paths"]["/users/me"]["get"]

    assert "requestBody" in login
    assert "200" in login["responses"]
    assert profile["security"] == [{"HTTPBearer": []}]
    scheme = document["components"]["securitySchemes"]["HTTPBearer"]
    assert scheme["type"] == "http"
    assert scheme["scheme"] == "bearer"
    assert scheme["bearerFormat"] == "JWT"
