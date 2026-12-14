
"""Unit tests for User and Calculation relationships."""

from sqlalchemy import inspect

from app.models import Calculation, User


def test_calculation_user_foreign_key():
    """Verify the foreign key references the users table."""

    foreign_keys = Calculation.__table__.c.user_id.foreign_keys

    assert len(foreign_keys) == 1

    foreign_key = next(iter(foreign_keys))

    assert foreign_key.target_fullname == "users.id"


def test_calculation_user_id_not_nullable():
    """Verify every calculation requires a user ID."""

    assert Calculation.__table__.c.user_id.nullable is False


def test_calculation_user_id_index():
    """Verify user ID is indexed."""

    assert Calculation.__table__.c.user_id.index is True


def test_user_calculations_relationship():
    """Verify the User one-to-many relationship."""

    relationship = inspect(User).relationships["calculations"]

    assert relationship.mapper.class_ is Calculation
    assert relationship.uselist is True
    assert relationship.back_populates == "user"


def test_calculation_user_relationship():
    """Verify the Calculation many-to-one relationship."""

    relationship = inspect(Calculation).relationships["user"]

    assert relationship.mapper.class_ is User
    assert relationship.uselist is False
    assert relationship.back_populates == "calculations"


def test_user_without_calculations():
    """Verify a new user has no calculations."""

    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test_hash"
    )

    assert user.calculations == []


def test_assign_calculation_to_user():
    """Verify assigning a calculation updates both sides."""

    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test_hash"
    )

    calculation = Calculation(
        a=10,
        b=5,
        type="add",
        result=15
    )

    calculation.user = user

    assert calculation.user is user
    assert calculation in user.calculations


def test_user_with_multiple_calculations():
    """Verify a user can have multiple calculations."""

    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test_hash"
    )

    addition = Calculation(
        a=10,
        b=5,
        type="add",
        result=15
    )

    subtraction = Calculation(
        a=10,
        b=5,
        type="subtract",
        result=5
    )

    user.calculations.extend([addition, subtraction])

    assert len(user.calculations) == 2
    assert addition.user is user
    assert subtraction.user is user


def test_remove_calculation_relationship():
    """Verify removing an object updates both sides."""

    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test_hash"
    )

    calculation = Calculation(
        a=10,
        b=5,
        type="multiply",
        result=50
    )

    user.calculations.append(calculation)
    user.calculations.remove(calculation)

    assert calculation not in user.calculations
    assert calculation.user is None
