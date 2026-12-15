
"""Unit tests for calculation business logic."""

from unittest.mock import MagicMock, patch

import pytest

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import (
    User,
    Add,
    Subtract,
    Multiply,
    Divide
)

from app.operations import InvalidResultError
from app.schemas import CalculationCreate

from app.services import (
    UserNotFoundError,
    create_calculation
)


@pytest.fixture
def db():
    """Provide a mocked database session."""

    return MagicMock(spec=Session)


@pytest.fixture
def existing_user():
    """Provide an existing user."""

    return User(
        id=1,
        username="testuser",
        email="test@example.com",
        password_hash="test-password-hash"
    )


@pytest.fixture
def calculation_data():
    """Provide valid calculation input."""

    return CalculationCreate(
        a=10,
        b=5,
        type="add"
    )


@pytest.mark.parametrize(
    "operation, model, expected",
    [
        ("add", Add, 15),
        ("subtract", Subtract, 5),
        ("multiply", Multiply, 50),
        ("divide", Divide, 2)
    ]
)
def test_create_calculation_success(
    db, existing_user, operation, model, expected
):
    """Verify successful creation for every operation."""

    db.get.return_value = existing_user

    data = CalculationCreate(
        a=10,
        b=5,
        type=operation
    )

    calculation = create_calculation(
        db=db,
        calculation_data=data,
        user_id=1
    )

    assert type(calculation) is model
    assert calculation.type == operation
    assert calculation.result == expected
    assert calculation.user_id == 1
    assert calculation.a == 10
    assert calculation.b == 5

    db.get.assert_called_once_with(User, 1)
    db.add.assert_called_once_with(calculation)
    db.flush.assert_called_once_with()
    db.refresh.assert_called_once_with(calculation)
    db.commit.assert_called_once_with()
    db.rollback.assert_not_called()


def test_create_calculation_user_not_found(
    db, calculation_data
):
    """Reject calculations for nonexistent users."""

    db.get.return_value = None

    with pytest.raises(
        UserNotFoundError,
        match="User not found"
    ):
        create_calculation(
            db,
            calculation_data,
            user_id=999
        )

    db.get.assert_called_once_with(User, 999)
    db.add.assert_not_called()
    db.flush.assert_not_called()
    db.refresh.assert_not_called()
    db.commit.assert_not_called()
    db.rollback.assert_called_once_with()


@pytest.mark.parametrize(
    "method",
    ["get", "add", "flush", "refresh", "commit"]
)
def test_create_calculation_database_failure(
    db, existing_user, calculation_data, method
):
    """Verify rollback when a database operation fails."""

    db.get.return_value = existing_user

    error = SQLAlchemyError("Database failure")

    getattr(db, method).side_effect = error

    with pytest.raises(SQLAlchemyError) as exc_info:
        create_calculation(
            db,
            calculation_data,
            user_id=1
        )

    assert exc_info.value is error

    db.rollback.assert_called_once_with()

    if method != "commit":
        db.commit.assert_not_called()


def test_create_calculation_invalid_result(
    db, existing_user
):
    """Verify rollback when arithmetic produces overflow."""

    db.get.return_value = existing_user

    data = CalculationCreate(
        a=1e308,
        b=1e308,
        type="multiply"
    )

    with pytest.raises(InvalidResultError):
        create_calculation(db, data, user_id=1)

    db.rollback.assert_called_once_with()
    db.add.assert_not_called()
    db.flush.assert_not_called()
    db.commit.assert_not_called()


def test_create_calculation_transaction_order(
    db, existing_user, calculation_data
):
    """Verify database operations execute in order."""

    db.get.return_value = existing_user

    create_calculation(
        db,
        calculation_data,
        user_id=1
    )

    methods = [
        call[0]
        for call in db.method_calls
    ]

    assert methods == [
        "get",
        "add",
        "flush",
        "refresh",
        "commit"
    ]


def test_create_calculation_uses_factory(
    db, existing_user, calculation_data
):
    """Verify the service delegates creation to the factory."""

    db.get.return_value = existing_user

    calculation = Add(
        user_id=1,
        a=10,
        b=5,
        result=15
    )

    with patch(
        "app.services.calculation.CalculationFactory.create",
        return_value=calculation
    ) as factory:

        result = create_calculation(
            db,
            calculation_data,
            user_id=1
        )

    factory.assert_called_once_with(
        data=calculation_data,
        user_id=1
    )

    assert result is calculation


def test_user_not_found_error_inheritance():
    """Verify the custom exception inherits ValueError."""

    assert issubclass(UserNotFoundError, ValueError)
