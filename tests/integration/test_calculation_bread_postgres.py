"""End-to-end calculation BREAD and ownership tests using real PostgreSQL."""

from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.auth.dependencies import create_user, get_db
from app.auth.tokens import create_access_token
from app.models import Add, Calculation, Divide, Multiply, Subtract
from app.schemas import UserCreate
from main import app


pytestmark = pytest.mark.postgres


@pytest.fixture
def bread_client(postgres_session, jwt_settings):
    """Exercise real HTTP routes with an isolated database transaction."""

    app.dependency_overrides[get_db] = lambda: postgres_session

    try:
        with patch("main.initialize_database"), patch("main.get_engine"):
            with TestClient(app) as client:
                yield client

    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def owner_headers(postgres_user, jwt_settings):
    token = create_access_token(postgres_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def other_user(postgres_session, user_data):
    unique = uuid4().hex

    registration = UserCreate(
        username=f"test_{unique}",
        email=f"test_{unique}@example.com",
        password=user_data["password"],
    )

    return create_user(postgres_session, registration)


def test_postgres_full_bread_lifecycle(
    bread_client, postgres_session, postgres_user, postgres_user_data
):
    """Log in and perform all five operations on a persistent record."""

    login = bread_client.post(
        "/users/login",
        json={
            "username": postgres_user.username,
            "password": postgres_user_data.password.get_secret_value(),
        },
    )

    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    empty = bread_client.get("/calculations", headers=headers)
    assert empty.status_code == 200
    assert empty.json() == []

    created = bread_client.post(
        "/calculations",
        headers=headers,
        json={"a": 10, "b": 5, "type": "Add"},
    )

    assert created.status_code == 201
    record = created.json()
    assert set(record) == {
        "id", "user_id", "a", "b", "type", "result", "created_at"
    }
    assert record["result"] == 15
    assert record["user_id"] == postgres_user.id
    assert record["type"] == "add"

    calculation_id = record["id"]
    url = f"/calculations/{calculation_id}"

    postgres_session.expunge_all()
    original = postgres_session.get(Calculation, calculation_id)
    assert type(original) is Add
    assert original.result == 15

    fetched = bread_client.get(url, headers=headers)
    assert fetched.status_code == 200
    assert fetched.json() == record

    listed = bread_client.get("/calculations", headers=headers)
    assert listed.status_code == 200
    assert listed.json() == [record]

    # Keep a reference to the original mapped instance to exercise the
    # identity-map edge case when the operation discriminator changes.
    edited = bread_client.put(
        url,
        headers=headers,
        json={"a": 20, "b": 4, "type": "Divide"},
    )

    assert edited.status_code == 200
    changed = edited.json()

    assert changed == {
        **record,
        "a": 20.0,
        "b": 4.0,
        "type": "divide",
        "result": 5.0,
    }

    reloaded = postgres_session.get(Calculation, calculation_id)
    assert type(reloaded) is Divide
    assert reloaded is not original
    assert reloaded.result == 5

    # Updating operands without changing the operation also works.
    edited_again = bread_client.put(
        url,
        headers=headers,
        json={"a": 18, "b": 3, "type": "divide"},
    )
    assert edited_again.status_code == 200
    assert edited_again.json()["result"] == 6
    assert edited_again.json()["id"] == calculation_id

    assert bread_client.get(url, headers=headers).json() == edited_again.json()

    removed = bread_client.delete(url, headers=headers)
    assert removed.status_code == 204
    assert removed.content == b""

    postgres_session.expunge_all()
    assert postgres_session.get(Calculation, calculation_id) is None

    for method in ("GET", "PUT", "DELETE"):
        kwargs = {"headers": headers}
        if method == "PUT":
            kwargs["json"] = {"a": 2, "b": 3, "type": "add"}

        missing = bread_client.request(method, url, **kwargs)
        assert missing.status_code == 404
        assert missing.json() == {"detail": "Calculation not found"}

    assert bread_client.get("/calculations", headers=headers).json() == []


@pytest.mark.parametrize(
    "operation, model, expected",
    [
        ("Add", Add, 15),
        ("Sub", Subtract, 5),
        ("Multiply", Multiply, 50),
        ("Divide", Divide, 2),
    ],
)
def test_postgres_add_all_operations(
    bread_client, owner_headers, postgres_session,
    operation, model, expected
):
    response = bread_client.post(
        "/calculations",
        headers=owner_headers,
        json={"a": 10, "b": 5, "type": operation},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["result"] == expected

    postgres_session.expunge_all()
    stored = postgres_session.get(Calculation, data["id"])

    assert type(stored) is model
    assert stored.result == expected
    assert stored.user_id == data["user_id"]


def test_postgres_browse_and_ownership_isolation(
    bread_client, owner_headers, other_user
):
    """A different user's token cannot list, read, edit or delete records."""

    other_headers = {
        "Authorization": f"Bearer {create_access_token(other_user.id)}"
    }

    own = []
    for a in (10, 20):
        response = bread_client.post(
            "/calculations",
            headers=owner_headers,
            json={"a": a, "b": 5, "type": "add"},
        )
        assert response.status_code == 201
        own.append(response.json())

    other = bread_client.post(
        "/calculations",
        headers=other_headers,
        json={"a": 100, "b": 3, "type": "multiply"},
    )
    assert other.status_code == 201

    owner_list = bread_client.get("/calculations", headers=owner_headers)
    other_list = bread_client.get("/calculations", headers=other_headers)
    assert owner_list.json() == own
    assert other_list.json() == [other.json()]

    url = f"/calculations/{own[0]['id']}"

    for method in ("GET", "PUT", "DELETE"):
        kwargs = {"headers": other_headers}
        if method == "PUT":
            kwargs["json"] = {"a": 7, "b": 2, "type": "divide"}

        forbidden = bread_client.request(method, url, **kwargs)

        assert forbidden.status_code == 404
        assert forbidden.json() == {"detail": "Calculation not found"}

    assert bread_client.get(url, headers=owner_headers).json() == own[0]
    assert bread_client.get(
        f"/calculations/{other.json()['id']}", headers=owner_headers
    ).status_code == 404

    # Clients cannot supply their own owner or result.
    forged = bread_client.post(
        "/calculations",
        headers=owner_headers,
        json={"a": 1, "b": 2, "type": "add", "user_id": other_user.id},
    )
    assert forged.status_code == 422

    assert bread_client.get("/calculations", headers=owner_headers).json() == own


@pytest.mark.parametrize(
    "invalid",
    [
        {"a": 10, "b": 0, "type": "divide"},
        {"a": 10, "b": 5, "type": "power"},
        {"a": True, "b": 5, "type": "add"},
        {"a": "10", "b": 5, "type": "add"},
        {"a": 10, "type": "add"},
        {"a": 10, "b": 5, "type": "add", "result": 999},
        {"a": 1e308, "b": 1e308, "type": "multiply"},
    ],
)
def test_postgres_invalid_create_and_edit(
    bread_client, owner_headers, invalid
):
    """Invalid requests cannot persist or overwrite a calculation."""

    response = bread_client.post(
        "/calculations", headers=owner_headers, json=invalid
    )
    assert response.status_code == 422
    assert bread_client.get("/calculations", headers=owner_headers).json() == []

    valid = bread_client.post(
        "/calculations",
        headers=owner_headers,
        json={"a": 10, "b": 5, "type": "add"},
    )
    assert valid.status_code == 201
    record = valid.json()
    url = f"/calculations/{record['id']}"

    rejected = bread_client.put(url, headers=owner_headers, json=invalid)
    assert rejected.status_code == 422

    fetched = bread_client.get(url, headers=owner_headers)
    assert fetched.status_code == 200
    assert fetched.json() == record
