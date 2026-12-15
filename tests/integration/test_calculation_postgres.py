
"""Calculation integration tests using real PostgreSQL."""

from uuid import uuid4

import pytest

from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError

from app.auth.dependencies import create_user
from app.models import (
    User,
    Calculation,
    Add,
    Subtract,
    Multiply,
    Divide,
)
from app.operations import InvalidResultError
from app.schemas import (
    UserCreate,
    CalculationCreate,
    CalculationRead,
)
from app.services import (
    UserNotFoundError,
    create_calculation,
)


pytestmark = pytest.mark.postgres


@pytest.fixture
def second_postgres_user(postgres_session, user_data):
    """Create a second user for ownership testing."""

    unique_id = uuid4().hex

    registration = UserCreate(
        username=f"test_{unique_id}",
        email=f"test_{unique_id}@example.com",
        password=user_data["password"],
    )

    return create_user(postgres_session, registration)


def get_missing_user_id(db):
    """Return a user ID that does not exist."""

    user_id = -1

    while db.get(User, user_id) is not None:
        user_id -= 1

    return user_id



def test_postgres_calculations_table_exists(postgres_engine):
    """Verify that the calculations table exists."""

    assert inspect(postgres_engine).has_table("calculations")


@pytest.mark.parametrize(
    "operation, model, expected",
    [
        ("add", Add, 15),
        ("subtract", Subtract, 5),
        ("multiply", Multiply, 50),
        ("divide", Divide, 2),
    ],
)
def test_postgres_calculation_persistence(
    postgres_session,
    postgres_user,
    operation,
    model,
    expected,
):
    """Verify calculation creation and database retrieval."""

    user_id = postgres_user.id

    data = CalculationCreate(
        a=10,
        b=5,
        type=operation,
    )

    calculation = create_calculation(
        postgres_session,
        data,
        user_id,
    )

    assert calculation.id is not None
    assert calculation.created_at is not None
    assert calculation.created_at.tzinfo is not None

    calculation_id = calculation.id

    postgres_session.expunge_all()

    stored = postgres_session.get(
        Calculation,
        calculation_id,
    )

    assert stored is not None
    assert type(stored) is model
    assert stored.id == calculation_id
    assert stored.user_id == user_id
    assert stored.type == operation
    assert stored.a == 10
    assert stored.b == 5
    assert stored.result == expected
    assert stored.created_at is not None


def test_postgres_polymorphic_query(
    postgres_session,
    postgres_user,
):
    """Verify that a base model query returns subclasses."""

    user_id = postgres_user.id

    operations = [
        ("add", Add),
        ("subtract", Subtract),
        ("multiply", Multiply),
        ("divide", Divide),
    ]

    for operation, _ in operations:
        create_calculation(
            postgres_session,
            CalculationCreate(
                a=10,
                b=5,
                type=operation,
            ),
            user_id,
        )

    postgres_session.expunge_all()

    calculations = postgres_session.scalars(
        select(Calculation).where(
            Calculation.user_id == user_id
        )
    ).all()

    assert len(calculations) == 4

    expected_models = dict(operations)

    for calculation in calculations:
        assert type(calculation) is expected_models[
            calculation.type
        ]



def test_postgres_bidirectional_relationship(
    postgres_session,
    postgres_user,
):
    """Verify relationships in both directions."""

    user_id = postgres_user.id

    calculation = create_calculation(
        postgres_session,
        CalculationCreate(a=10, b=5, type="add"),
        user_id,
    )

    calculation_id = calculation.id

    postgres_session.expunge_all()

    stored_user = postgres_session.get(User, user_id)

    stored_calculation = postgres_session.get(
        Calculation,
        calculation_id,
    )

    assert stored_calculation.user.id == user_id
    assert stored_calculation in stored_user.calculations


def test_postgres_multiple_calculations(
    postgres_session,
    postgres_user,
):
    """Verify one user can own multiple calculations."""

    user_id = postgres_user.id

    for operation in ("add", "subtract", "multiply"):
        create_calculation(
            postgres_session,
            CalculationCreate(
                a=10,
                b=5,
                type=operation,
            ),
            user_id,
        )

    postgres_session.expunge_all()

    stored_user = postgres_session.get(User, user_id)

    assert len(stored_user.calculations) == 3

    assert {
        calculation.type
        for calculation in stored_user.calculations
    } == {"add", "subtract", "multiply"}


def test_postgres_calculation_ownership(
    postgres_session,
    postgres_user,
    second_postgres_user,
):
    """Verify calculations belong to the correct users."""

    first_user_id = postgres_user.id
    second_user_id = second_postgres_user.id

    first = create_calculation(
        postgres_session,
        CalculationCreate(a=10, b=5, type="add"),
        first_user_id,
    )

    second = create_calculation(
        postgres_session,
        CalculationCreate(a=10, b=5, type="multiply"),
        second_user_id,
    )

    first_id = first.id
    second_id = second.id

    postgres_session.expunge_all()

    first_user = postgres_session.get(
        User,
        first_user_id,
    )

    second_user = postgres_session.get(
        User,
        second_user_id,
    )

    assert {
        calculation.id
        for calculation in first_user.calculations
    } == {first_id}

    assert {
        calculation.id
        for calculation in second_user.calculations
    } == {second_id}


def test_postgres_calculation_unknown_user(
    postgres_session,
):
    """Reject calculations for nonexistent users."""

    user_id = get_missing_user_id(postgres_session)

    data = CalculationCreate(
        a=10,
        b=5,
        type="add",
    )

    with pytest.raises(
        UserNotFoundError,
        match="User not found",
    ):
        create_calculation(
            postgres_session,
            data,
            user_id,
        )

    assert postgres_session.scalars(
        select(Calculation).where(
            Calculation.user_id == user_id
        )
    ).all() == []



def test_postgres_calculation_foreign_key(
    postgres_session,
):
    """Verify PostgreSQL rejects invalid user IDs."""

    user_id = get_missing_user_id(postgres_session)

    calculation = Add(
        user_id=user_id,
        a=10,
        b=5,
        result=15,
    )

    postgres_session.add(calculation)

    with pytest.raises(IntegrityError) as exc:
        postgres_session.flush()

    assert exc.value.orig.pgcode == "23503"

    assert (
        exc.value.orig.diag.constraint_name
        == "calculations_user_id_fkey"
    )

    postgres_session.rollback()


def test_postgres_invalid_calculation_type(
    postgres_session,
    postgres_user,
):
    """Verify PostgreSQL rejects unsupported operations."""

    with pytest.raises(IntegrityError) as exc:
        postgres_session.execute(
            text(
                """
                INSERT INTO calculations
                    (user_id, a, b, type, result)
                VALUES
                    (:user_id, 10, 5, 'invalid', 15)
                """
            ),
            {"user_id": postgres_user.id},
        )

    assert exc.value.orig.pgcode == "23514"

    assert (
        exc.value.orig.diag.constraint_name
        == "ck_calculation_valid_type"
    )

    postgres_session.rollback()


def test_postgres_division_by_zero(
    postgres_session,
    postgres_user,
):
    """Verify database-level division-by-zero protection."""

    calculation = Divide(
        user_id=postgres_user.id,
        a=10,
        b=0,
        result=0,
    )

    postgres_session.add(calculation)

    with pytest.raises(IntegrityError) as exc:
        postgres_session.flush()

    assert exc.value.orig.pgcode == "23514"

    assert (
        exc.value.orig.diag.constraint_name
        == "ck_calculation_nonzero_divisor"
    )

    postgres_session.rollback()


@pytest.mark.parametrize(
    "field",
    ["user_id", "a", "b", "type", "result", "created_at"],
)
def test_postgres_calculation_required_fields(
    postgres_session,
    postgres_user,
    field,
):
    """Verify PostgreSQL rejects NULL required fields."""

    data = {
        "user_id": postgres_user.id,
        "a": 10,
        "b": 5,
        "type": "add",
        "result": 15,
    }

    calculation = create_calculation(
        postgres_session,
        CalculationCreate(
            a=data["a"],
            b=data["b"],
            type=data["type"],
        ),
        data["user_id"],
    )

    # The column name comes from the fixed parameter list.
    with pytest.raises(IntegrityError) as exc:
        postgres_session.execute(
            text(
                f"""
                UPDATE calculations
                SET {field} = NULL
                WHERE id = :calculation_id
                """
            ),
            {"calculation_id": calculation.id},
        )

    assert exc.value.orig.pgcode == "23502"
    assert exc.value.orig.diag.column_name == field

    postgres_session.rollback()



def test_postgres_calculation_rollback(
    postgres_session,
    postgres_user,
):
    """Verify uncommitted calculations are rolled back."""

    calculation = Add(
        user_id=postgres_user.id,
        a=10,
        b=5,
        result=15,
    )

    postgres_session.add(calculation)
    postgres_session.flush()

    calculation_id = calculation.id

    postgres_session.rollback()

    assert postgres_session.get(
        Calculation,
        calculation_id,
    ) is None


def test_postgres_calculation_session_recovery(
    postgres_session,
    postgres_user,
):
    """Verify the session recovers after a constraint failure."""

    user_id = postgres_user.id

    invalid = Divide(
        user_id=user_id,
        a=10,
        b=0,
        result=0,
    )

    postgres_session.add(invalid)

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()

    valid = create_calculation(
        postgres_session,
        CalculationCreate(
            a=10,
            b=5,
            type="divide",
        ),
        user_id,
    )

    assert valid.id is not None
    assert valid.result == 2

    assert postgres_session.execute(
        text("SELECT 1")
    ).scalar_one() == 1


def test_postgres_calculation_overflow_recovery(
    postgres_session,
    postgres_user,
):
    """Verify arithmetic failure does not persist invalid data."""

    user_id = postgres_user.id

    invalid_data = CalculationCreate(
        a=1e308,
        b=1e308,
        type="multiply",
    )

    with pytest.raises(InvalidResultError):
        create_calculation(
            postgres_session,
            invalid_data,
            user_id,
        )

    calculations = postgres_session.scalars(
        select(Calculation).where(
            Calculation.user_id == user_id
        )
    ).all()

    assert calculations == []

    valid = create_calculation(
        postgres_session,
        CalculationCreate(
            a=10,
            b=5,
            type="multiply",
        ),
        user_id,
    )

    assert valid.result == 50


def test_postgres_committed_calculation_survives_rollback(
    postgres_session,
    postgres_user,
):
    """Verify rollback preserves earlier committed calculations."""

    user_id = postgres_user.id

    committed = create_calculation(
        postgres_session,
        CalculationCreate(a=10, b=5, type="add"),
        user_id,
    )

    committed_id = committed.id

    pending = Multiply(
        user_id=user_id,
        a=10,
        b=5,
        result=50,
    )

    postgres_session.add(pending)
    postgres_session.flush()

    pending_id = pending.id

    postgres_session.rollback()
    postgres_session.expunge_all()

    assert postgres_session.get(
        Calculation,
        committed_id,
    ) is not None

    assert postgres_session.get(
        Calculation,
        pending_id,
    ) is None



@pytest.mark.parametrize(
    "operation, expected",
    [
        ("add", 15),
        ("subtract", 5),
        ("multiply", 50),
        ("divide", 2),
    ],
)
def test_postgres_calculation_read_schema(
    postgres_session,
    postgres_user,
    operation,
    expected,
):
    """Verify serialization of persisted calculations."""

    user_id = postgres_user.id

    calculation = create_calculation(
        postgres_session,
        CalculationCreate(
            a=10,
            b=5,
            type=operation,
        ),
        user_id,
    )

    calculation_id = calculation.id

    postgres_session.expunge_all()

    stored = postgres_session.get(
        Calculation,
        calculation_id,
    )

    response = CalculationRead.model_validate(stored)

    data = response.model_dump()

    assert data["id"] == calculation_id
    assert data["user_id"] == user_id
    assert data["a"] == 10
    assert data["b"] == 5
    assert data["type"] == operation
    assert data["result"] == expected
    assert data["created_at"] is not None

    assert set(data) == {
        "id",
        "user_id",
        "a",
        "b",
        "type",
        "result",
        "created_at",
    }
