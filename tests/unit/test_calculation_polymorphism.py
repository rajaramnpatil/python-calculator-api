
"""Unit tests for SQLAlchemy calculation polymorphism."""

import pytest

from sqlalchemy import inspect
from sqlalchemy.exc import InvalidRequestError

from app.models import (
    Calculation,
    Add,
    Subtract,
    Multiply,
    Divide
)


CALCULATION_TYPES = [
    (Add, "add"),
    (Subtract, "subtract"),
    (Multiply, "multiply"),
    (Divide, "divide")
]


def test_polymorphic_discriminator():
    """Verify the polymorphic discriminator column."""

    mapper = inspect(Calculation)

    assert mapper.polymorphic_on.name == "type"


def test_polymorphic_abstract_base():
    """Verify Calculation is a polymorphic abstract model."""

    assert inspect(Calculation).polymorphic_abstract is True


def test_base_calculation_cannot_be_instantiated():
    """Prevent direct creation of the abstract model."""

    with pytest.raises(InvalidRequestError):
        Calculation(
            user_id=1,
            a=10,
            b=5,
            result=15
        )


@pytest.mark.parametrize(
    "model, identity",
    CALCULATION_TYPES
)
def test_calculation_subclass_inheritance(model, identity):
    """Verify each model inherits Calculation."""

    assert issubclass(model, Calculation)


@pytest.mark.parametrize(
    "model, identity",
    CALCULATION_TYPES
)
def test_polymorphic_identity(model, identity):
    """Verify each subclass has the correct identity."""

    assert inspect(model).polymorphic_identity == identity


@pytest.mark.parametrize(
    "model, identity",
    CALCULATION_TYPES
)
def test_single_table_inheritance(model, identity):
    """Verify all subclasses share the same table."""

    assert model.__table__ is Calculation.__table__
    assert model.__table__.name == "calculations"


@pytest.mark.parametrize(
    "model, identity",
    CALCULATION_TYPES
)
def test_automatic_calculation_type(model, identity):
    """Verify automatic assignment of calculation type."""

    calculation = model(
        user_id=1,
        a=10,
        b=5,
        result=15
    )

    assert calculation.type == identity
    assert isinstance(calculation, Calculation)
    assert isinstance(calculation, model)


@pytest.mark.parametrize(
    "model, identity",
    CALCULATION_TYPES
)
def test_polymorphic_mapper_registration(model, identity):
    """Verify subclass registration in the base mapper."""

    mapper = inspect(Calculation)

    assert mapper.polymorphic_map[identity].class_ is model


@pytest.mark.parametrize(
    "model, a, b, result",
    [
        (Add, 10, 5, 15),
        (Subtract, 10, 5, 5),
        (Multiply, 10, 5, 50),
        (Divide, 10, 5, 2)
    ]
)
def test_subclass_inherited_attributes(model, a, b, result):
    """Verify subclasses inherit calculation attributes."""

    calculation = model(
        user_id=1,
        a=a,
        b=b,
        result=result
    )

    assert calculation.user_id == 1
    assert calculation.a == a
    assert calculation.b == b
    assert calculation.result == result
