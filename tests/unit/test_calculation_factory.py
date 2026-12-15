
"""Unit tests for the calculation factory."""

import pytest

from app.factories import CalculationFactory

from app.models import (
    Calculation,
    Add,
    Subtract,
    Multiply,
    Divide
)

from app.operations import (
    OPERATIONS,
    InvalidResultError
)

from app.schemas import CalculationCreate


@pytest.mark.parametrize(
    "operation, model, expected",
    [
        ("add", Add, 15),
        ("subtract", Subtract, 5),
        ("multiply", Multiply, 50),
        ("divide", Divide, 2)
    ]
)
def test_factory_creates_correct_subclass(
    operation, model, expected
):
    """Verify subclass selection and calculated result."""

    data = CalculationCreate(
        a=10,
        b=5,
        type=operation
    )

    calculation = CalculationFactory.create(
        data=data,
        user_id=1
    )

    assert type(calculation) is model
    assert isinstance(calculation, Calculation)
    assert calculation.type == operation
    assert calculation.result == expected
    assert calculation.a == 10
    assert calculation.b == 5
    assert calculation.user_id == 1


@pytest.mark.parametrize(
    "operation, a, b, expected",
    [
        ("add", -10, 5, -5),
        ("add", 0, 0, 0),
        ("subtract", 5, 10, -5),
        ("subtract", -5, -10, 5),
        ("multiply", 2.5, 4, 10),
        ("multiply", -5, 4, -20),
        ("multiply", 10, 0, 0),
        ("divide", 5, 2, 2.5),
        ("divide", -10, 5, -2),
        ("divide", 0, 5, 0)
    ]
)
def test_factory_calculation_results(
    operation, a, b, expected
):
    """Verify calculation results for different operands."""

    data = CalculationCreate(
        a=a,
        b=b,
        type=operation
    )

    calculation = CalculationFactory.create(
        data=data,
        user_id=1
    )

    assert calculation.result == pytest.approx(expected)


@pytest.mark.parametrize(
    "operation, model",
    [
        (" ADD ", Add),
        ("Sub", Subtract),
        ("SUBTRACT", Subtract),
        ("Multiply", Multiply),
        (" DIVIDE ", Divide)
    ]
)
def test_factory_normalized_operation(operation, model):
    """Verify normalized operation names work."""

    data = CalculationCreate(
        a=10,
        b=5,
        type=operation
    )

    calculation = CalculationFactory.create(
        data=data,
        user_id=1
    )

    assert type(calculation) is model


@pytest.mark.parametrize("user_id", [1, 10, 100])
def test_factory_assigns_user_id(user_id):
    """Verify calculation ownership is assigned."""

    data = CalculationCreate(
        a=10,
        b=5,
        type="add"
    )

    calculation = CalculationFactory.create(
        data=data,
        user_id=user_id
    )

    assert calculation.user_id == user_id


def test_factory_creates_independent_objects():
    """Verify each factory call creates a new object."""

    data = CalculationCreate(
        a=10,
        b=5,
        type="add"
    )

    first = CalculationFactory.create(data, 1)
    second = CalculationFactory.create(data, 2)

    assert first is not second
    assert first.user_id == 1
    assert second.user_id == 2
    assert first.result == second.result


def test_factory_does_not_modify_input():
    """Verify the original schema remains unchanged."""

    data = CalculationCreate(
        a=10,
        b=5,
        type="add"
    )

    original = data.model_dump()

    CalculationFactory.create(data, 1)

    assert data.model_dump() == original


def test_factory_supported_operations():
    """Verify factory and arithmetic operation consistency."""

    assert set(CalculationFactory._models) == set(OPERATIONS)


@pytest.mark.parametrize(
    "operation, a, b",
    [
        ("add", 1e308, 1e308),
        ("subtract", 1e308, -1e308),
        ("multiply", 1e308, 1e308),
        ("divide", 1e308, 1e-308)
    ]
)
def test_factory_rejects_nonfinite_results(operation, a, b):
    """Verify arithmetic errors propagate from the factory."""

    data = CalculationCreate(
        a=a,
        b=b,
        type=operation
    )

    with pytest.raises(
        InvalidResultError,
        match="non-finite result"
    ):
        CalculationFactory.create(data, 1)


def test_factory_creates_unpersisted_object():
    """Verify factory creation does not persist the object."""

    data = CalculationCreate(
        a=10,
        b=5,
        type="add"
    )

    calculation = CalculationFactory.create(data, 1)

    assert calculation.id is None
    assert calculation.created_at is None
