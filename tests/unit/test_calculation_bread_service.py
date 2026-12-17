"""Calculation mutation transaction handling tests."""

from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import Add
from app.schemas import CalculationCreate
from app.services import edit_calculation, delete_calculation


@pytest.fixture
def calculation_session():
    """Return a session with one existing calculation."""

    db = MagicMock(spec=Session)
    db.scalars.return_value.one_or_none.return_value = Add(
        id=1, user_id=42, a=10, b=5, result=15
    )
    return db


def test_edit_database_failure_rolls_back(calculation_session):
    calculation_session.execute.side_effect = SQLAlchemyError("Write failed")

    with pytest.raises(SQLAlchemyError):
        edit_calculation(
            calculation_session,
            1,
            CalculationCreate(a=12, b=3, type="divide"),
            42,
        )

    calculation_session.rollback.assert_called_once()
    calculation_session.commit.assert_not_called()


def test_delete_database_failure_rolls_back(calculation_session):
    calculation_session.delete.side_effect = SQLAlchemyError("Delete failed")

    with pytest.raises(SQLAlchemyError):
        delete_calculation(calculation_session, 1, 42)

    calculation_session.rollback.assert_called_once()
    calculation_session.commit.assert_not_called()


@pytest.mark.parametrize("operation", ["edit", "delete"])
def test_mutation_commit_failure_rolls_back(calculation_session, operation):
    calculation_session.commit.side_effect = SQLAlchemyError("Commit failed")

    with pytest.raises(SQLAlchemyError):
        if operation == "edit":
            edit_calculation(
                calculation_session,
                1,
                CalculationCreate(a=12, b=3, type="divide"),
                42,
            )
        else:
            delete_calculation(calculation_session, 1, 42)

    calculation_session.commit.assert_called_once()
    calculation_session.rollback.assert_called_once()
