"""Login integration tests using real PostgreSQL."""

from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.auth.dependencies import get_db, verify_password
from app.models import User
from main import app


pytestmark = pytest.mark.postgres


@pytest.fixture
def login_client(postgres_session, jwt_settings):
    """Use isolated PostgreSQL transactions for API calls."""

    app.dependency_overrides[get_db] = lambda: postgres_session

    try:
        with patch("main.initialize_database"), patch("main.get_engine"):
            with TestClient(app) as client:
                yield client

    finally:
        app.dependency_overrides.pop(get_db, None)


def test_postgres_registration_login_and_profile(
    login_client, postgres_user_data, postgres_session
):
    registration = {
        "username": postgres_user_data.username,
        "email": str(postgres_user_data.email),
        "password": postgres_user_data.password.get_secret_value(),
    }

    registered = login_client.post("/users/register", json=registration)
    assert registered.status_code == 201
    public_user = registered.json()

    postgres_session.expunge_all()

    stored = postgres_session.get(User, public_user["id"])
    assert stored is not None
    assert stored.password_hash != registration["password"]
    assert verify_password(registration["password"], stored.password_hash)

    response = login_client.post(
        "/users/login",
        json={
            "username": registration["username"],
            "password": registration["password"],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["user"] == public_user
    assert data["token_type"] == "bearer"
    assert stored.password_hash not in response.text
    assert registration["password"] not in response.text

    postgres_session.expunge_all()

    profile = login_client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )

    assert profile.status_code == 200
    assert profile.json() == public_user


@pytest.mark.parametrize("unknown_user", [False, True])
def test_postgres_login_invalid_credentials(
    login_client, postgres_user, unknown_user
):
    username = (
        f"unknown_{uuid4().hex}" if unknown_user else postgres_user.username
    )

    response = login_client.post(
        "/users/login",
        json={"username": username, "password": "WrongPassword123!"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}
    assert "access_token" not in response.json()
