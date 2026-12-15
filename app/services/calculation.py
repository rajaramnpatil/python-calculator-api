
"""Business logic for calculation management."""

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_user_by_id
from app.factories import CalculationFactory
from app.models import Calculation
from app.schemas import CalculationCreate


class UserNotFoundError(ValueError):
    """Raised when the calculation owner does not exist."""


def create_calculation(
    db: Session,
    calculation_data: CalculationCreate,
    user_id: int
) -> Calculation:
    """Create and persist a calculation for an existing user."""

    try:
        user = get_user_by_id(db, user_id)

        if user is None:
            raise UserNotFoundError("User not found")

        calculation = CalculationFactory.create(
            data=calculation_data,
            user_id=user_id
        )

        db.add(calculation)
        db.flush()
        db.refresh(calculation)
        db.commit()

    except (SQLAlchemyError, ValueError):
        db.rollback()
        raise

    return calculation
