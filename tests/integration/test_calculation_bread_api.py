"""HTTP error handling, access-token requirements and OpenAPI tests."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_db
from app.auth.tokens import create_access_token
from app.models import User
from app.services import UserNotFoundError
from main import app


REQUESTS = [
    ("GET", "/calculations", "browse_calculations", None),
    ("GET", "/calculations/1", "read_calculation", None),
    ("POST", "/calculations", "create_calculation", {"a": 10, "b": 5, "type": "add"}),
    ("PUT", "/calculations/1", "edit_calculation", {"a": 10, "b": 5, "type": "add"}),
    ("DELETE", "/calculations/1", "delete_calculation", None),
]


@pytest.fixture
def bread_api_client(jwt_settings):
    """Mock the database while leaving actual route authentication enabled."""

    db = MagicMock(spec=Session)
    db.get.return_value = User(id=42, username="bread_api_user")

    app.dependency_overrides[get_db] = lambda: db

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
def auth_headers(jwt_settings):
    return {"Authorization": f"Bearer {create_access_token(42)}"}


@pytest.mark.parametrize("method,path,service,payload", REQUESTS)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer invalid.token"}])
def test_all_bread_endpoints_require_authentication(
    bread_api_client, method, path, service, payload, headers
):
    with patch(f"app.routes.calculations.{service}") as mock_service:
        response = bread_api_client.request(
            method, path, headers=headers, json=payload
        )

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    mock_service.assert_not_called()


@pytest.mark.parametrize("method,path,service,payload", REQUESTS)
def test_bread_database_errors(
    bread_api_client, auth_headers, method, path, service, payload
):
    with patch(
        f"app.routes.calculations.{service}",
        side_effect=SQLAlchemyError("Private database details"),
    ):
        response = bread_api_client.request(
            method, path, headers=auth_headers, json=payload
        )

    assert response.status_code == 500
    assert response.json() == {"detail": "Unable to process calculation"}
    assert "Private database details" not in response.text


def test_add_user_disappears(bread_api_client, auth_headers):
    with patch(
        "app.routes.calculations.create_calculation",
        side_effect=UserNotFoundError("User not found"),
    ):
        response = bread_api_client.post(
            "/calculations",
            headers=auth_headers,
            json={"a": 10, "b": 5, "type": "add"},
        )

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize("calculation_id", ["0", "-1", "abc", "2147483648"])
def test_invalid_path_id(bread_api_client, auth_headers, calculation_id):
    with patch("app.routes.calculations.read_calculation") as service:
        response = bread_api_client.get(
            f"/calculations/{calculation_id}", headers=auth_headers
        )

    assert response.status_code == 422
    service.assert_not_called()


def test_bread_openapi(bread_api_client):
    response = bread_api_client.get("/openapi.json")
    assert response.status_code == 200

    paths = response.json()["paths"]
    collection = paths["/calculations"]
    item = paths["/calculations/{calculation_id}"]

    assert set(collection) == {"get", "post"}
    assert set(item) == {"get", "put", "delete"}
    assert "201" in collection["post"]["responses"]
    assert "204" in item["delete"]["responses"]

    for method, path, _, _ in REQUESTS:
        documented_path = path.replace("/1", "/{calculation_id}")
        operation = paths[documented_path][method.lower()]
        assert operation["security"] == [{"HTTPBearer": []}]
