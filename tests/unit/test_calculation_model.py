
"""Unit tests for the Calculation model."""

import pytest

from sqlalchemy import CheckConstraint

from app.database import Base
from app.models import (
    Calculation,
    Add,
    Subtract,
    Multiply,
    Divide
)

CALCULATION_MODELS = {
    "add": Add,
    "subtract": Subtract,
    "multiply": Multiply,
    "divide": Divide
}

def test_calculation_table_name():
    """Verify the calculation table name."""

    assert Calculation.__tablename__ == "calculations"


def test_calculation_inherits_base():
    """Verify Calculation inherits SQLAlchemy Base."""

    assert issubclass(Calculation, Base)


def test_calculation_metadata_registration():
    """Verify Calculation is registered in metadata."""

    assert "calculations" in Base.metadata.tables


def test_calculation_columns():
    """Verify all required columns exist."""

    expected_columns = {
    "id",
    "user_id",
    "a",
    "b",
    "type",
    "result",
    "created_at"
    }

    assert set(
        Calculation.__table__.columns.keys()
    ) == expected_columns


def test_calculation_primary_key():
    """Verify the primary key configuration."""

    assert Calculation.__table__.c.id.primary_key


@pytest.mark.parametrize(
    "column_name",
    ["user_id", "a", "b", "type", "result", "created_at"]
)
def test_calculation_required_columns(column_name):
    """Verify required columns are not nullable."""

    column = Calculation.__table__.c[column_name]

    assert column.nullable is False


def test_calculation_type_length():
    """Verify the operation type length."""

    assert Calculation.__table__.c.type.type.length == 20


def test_calculation_timestamp_default():
    """Verify the database timestamp default."""

    column = Calculation.__table__.c.created_at

    assert column.server_default is not None
    assert column.type.timezone is True


def test_calculation_constraints():
    """Verify database check constraints."""

    constraints = {
        constraint.name
        for constraint in Calculation.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert constraints == {
        "ck_calculation_valid_type",
        "ck_calculation_nonzero_divisor"
    }


@pytest.mark.parametrize(
    "operation, a, b, result",
    [
        ("add", 10, 5, 15),
        ("subtract", 10, 5, 5),
        ("multiply", 10, 5, 50),
        ("divide", 10, 5, 2),
        ("add", -10, 5, -5),
        ("multiply", 2.5, 4, 10)
    ]
)
def test_calculation_creation(operation, a, b, result):
    """Verify calculation object creation."""

    calculation = CALCULATION_MODELS[operation](
    user_id=1,
    a=a,
    b=b,
    result=result
    )

    assert calculation.user_id == 1
    assert calculation.a == a
    assert calculation.b == b
    assert calculation.type == operation
    assert calculation.result == pytest.approx(result)
