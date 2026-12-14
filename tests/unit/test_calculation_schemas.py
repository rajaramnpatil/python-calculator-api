
"""Unit tests for calculation Pydantic schemas."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.models import Calculation
from app.schemas import (
    BaseSchema,
    CalculationCreate,
    CalculationRead
)


def test_calculation_schema_inheritance():
    """Verify both schemas inherit BaseSchema."""

    assert issubclass(CalculationCreate, BaseSchema)
    assert issubclass(CalculationRead, BaseSchema)


@pytest.mark.parametrize(
    "operation",
    ["add", "subtract", "multiply", "divide"]
)
def test_valid_calculation_types(operation):
    """Verify all supported calculation types."""

    calculation = CalculationCreate(
        a=10,
        b=5,
        type=operation
    )

    assert calculation.a == 10.0
    assert calculation.b == 5.0
    assert calculation.type == operation


@pytest.mark.parametrize(
    "operation, expected",
    [
        ("ADD", "add"),
        (" Add ", "add"),
        ("SUBTRACT", "subtract"),
        ("Sub", "subtract"),
        (" sub ", "subtract"),
        ("Multiply", "multiply"),
        (" Divide ", "divide")
    ]
)
def test_calculation_type_normalization(operation, expected):
    """Verify operation name normalization."""

    calculation = CalculationCreate(
        a=10,
        b=5,
        type=operation
    )

    assert calculation.type == expected


@pytest.mark.parametrize(
    "operation",
    [
        "",
        " ",
        "power",
        "modulo",
        "invalid",
        None,
        123,
        True,
        [],
        {}
    ]
)
def test_invalid_calculation_types(operation):
    """Reject unsupported calculation types."""

    with pytest.raises(ValidationError):
        CalculationCreate(
            a=10,
            b=5,
            type=operation
        )


@pytest.mark.parametrize(
    "a, b",
    [
        (10, 5),
        (2.5, 1.5),
        (-10, 5),
        (10, -5),
        (-10, -5),
        (0, 0),
        (0.1, 0.2),
        (1e100, 1e100)
    ]
)
def test_valid_calculation_operands(a, b):
    """Accept valid finite numeric operands."""

    calculation = CalculationCreate(
        a=a,
        b=b,
        type="add"
    )

    assert calculation.a == float(a)
    assert calculation.b == float(b)
    assert isinstance(calculation.a, float)
    assert isinstance(calculation.b, float)


@pytest.mark.parametrize("field", ["a", "b"])
@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        "10",
        "",
        None,
        [],
        {},
        float("nan"),
        float("inf"),
        float("-inf"),
        10 ** 400
    ]
)
def test_invalid_calculation_operands(field, value):
    """Reject invalid operands in either field."""

    data = {
        "a": 10,
        "b": 5,
        "type": "add"
    }

    data[field] = value

    with pytest.raises(ValidationError):
        CalculationCreate(**data)


@pytest.mark.parametrize("divisor", [0, 0.0, -0.0])
def test_division_by_zero(divisor):
    """Reject division by zero."""

    with pytest.raises(
        ValidationError,
        match="Cannot divide by zero"
    ):
        CalculationCreate(
            a=10,
            b=divisor,
            type="divide"
        )


@pytest.mark.parametrize("divisor", [2, -2, 0.5])
def test_valid_division(divisor):
    """Accept nonzero divisors."""

    calculation = CalculationCreate(
        a=10,
        b=divisor,
        type="divide"
    )

    assert calculation.b == divisor


@pytest.mark.parametrize(
    "operation",
    ["add", "subtract", "multiply"]
)
def test_zero_operand_for_other_operations(operation):
    """Allow zero for operations other than division."""

    calculation = CalculationCreate(
        a=10,
        b=0,
        type=operation
    )

    assert calculation.b == 0


@pytest.mark.parametrize("field", ["a", "b", "type"])
def test_missing_required_fields(field):
    """Reject requests with missing required fields."""

    data = {
        "a": 10,
        "b": 5,
        "type": "add"
    }

    del data[field]

    with pytest.raises(ValidationError):
        CalculationCreate(**data)


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", 1),
        ("user_id", 1),
        ("result", 15),
        ("created_at", "2026-01-01"),
        ("unknown", "value")
    ]
)
def test_calculation_create_extra_fields(field, value):
    """Reject unexpected or server-managed fields."""

    data = {
        "a": 10,
        "b": 5,
        "type": "add"
    }

    data[field] = value

    with pytest.raises(ValidationError):
        CalculationCreate(**data)


def test_calculation_create_serialization():
    """Verify normalized request serialization."""

    calculation = CalculationCreate(
        a=10,
        b=5,
        type=" ADD "
    )

    assert calculation.model_dump() == {
        "a": 10.0,
        "b": 5.0,
        "type": "add"
    }


def test_calculation_read_creation():
    """Verify creation of a calculation response."""

    timestamp = datetime.now(timezone.utc)

    calculation = CalculationRead(
        id=1,
        user_id=2,
        a=10,
        b=5,
        type="add",
        result=15,
        created_at=timestamp
    )

    assert calculation.id == 1
    assert calculation.user_id == 2
    assert calculation.a == 10.0
    assert calculation.b == 5.0
    assert calculation.type == "add"
    assert calculation.result == 15.0
    assert calculation.created_at == timestamp


def test_calculation_read_from_sqlalchemy_model():
    """Verify ORM model to Pydantic schema conversion."""

    timestamp = datetime.now(timezone.utc)

    calculation = Calculation(
        id=1,
        user_id=2,
        a=10,
        b=5,
        type="multiply",
        result=50,
        created_at=timestamp
    )

    response = CalculationRead.model_validate(calculation)

    assert response.id == calculation.id
    assert response.user_id == calculation.user_id
    assert response.a == calculation.a
    assert response.b == calculation.b
    assert response.type == calculation.type
    assert response.result == calculation.result
    assert response.created_at == calculation.created_at


def test_calculation_read_serialization():
    """Verify the response exposes only expected fields."""

    calculation = CalculationRead(
        id=1,
        user_id=2,
        a=10,
        b=5,
        type="subtract",
        result=5,
        created_at=datetime.now(timezone.utc)
    )

    assert set(calculation.model_dump()) == {
        "id",
        "user_id",
        "a",
        "b",
        "type",
        "result",
        "created_at"
    }


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "user_id",
        "a",
        "b",
        "type",
        "result",
        "created_at"
    ]
)
def test_calculation_read_missing_fields(field):
    """Reject incomplete calculation responses."""

    data = {
        "id": 1,
        "user_id": 2,
        "a": 10,
        "b": 5,
        "type": "add",
        "result": 15,
        "created_at": datetime.now(timezone.utc)
    }

    del data[field]

    with pytest.raises(ValidationError):
        CalculationRead(**data)


def test_calculation_read_extra_fields():
    """Reject unexpected response fields."""

    with pytest.raises(ValidationError):
        CalculationRead(
            id=1,
            user_id=2,
            a=10,
            b=5,
            type="add",
            result=15,
            created_at=datetime.now(timezone.utc),
            password_hash="unexpected"
        )
