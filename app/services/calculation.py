
"""Business logic for calculation management."""

from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_user_by_id
from app.factories import CalculationFactory
from app.models import Calculation
from app.schemas import CalculationCreate


class UserNotFoundError(ValueError):
    """Raised when the calculation owner does not exist."""


class CalculationNotFoundError(ValueError):
    """Raised when the calculation is missing or belongs to another user."""


def browse_calculations(
    db: Session,
    user_id: int
) -> list[Calculation]:
    """Return only calculations owned by the authenticated user."""

    statement = (
        select(Calculation)
        .where(Calculation.user_id == user_id)
        .order_by(Calculation.id)
    )

    return list(db.scalars(statement).all())


def read_calculation(
    db: Session,
    calculation_id: int,
    user_id: int,
    *,
    lock: bool = False
) -> Calculation:
    """Find an owned calculation, optionally locking its row for mutation."""

    statement = select(Calculation).where(
        Calculation.id == calculation_id,
        Calculation.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    calculation = db.scalars(statement).one_or_none()

    if calculation is None:
        raise CalculationNotFoundError("Calculation not found")

    return calculation


def edit_calculation(
    db: Session,
    calculation_id: int,
    calculation_data: CalculationCreate,
    user_id: int
) -> Calculation:
    """Replace the operands and operation while preserving record identity."""

    try:
        existing = read_calculation(
            db, calculation_id, user_id, lock=True
        )

        replacement = CalculationFactory.create(
            data=calculation_data,
            user_id=user_id
        )

        # The operation is also SQLAlchemy's polymorphic discriminator.
        # Detach the original instance before changing its discriminator.
        # Use the mapped table for the SQLAlchemy UPDATE so the ORM does
        # not synchronize the old subclass. Reload the new concrete subclass.
        db.expunge(existing)

        statement = (
            update(Calculation.__table__)
            .where(
                Calculation.id == calculation_id,
                Calculation.user_id == user_id
            )
            .values(
                a=replacement.a,
                b=replacement.b,
                type=replacement.type,
                result=replacement.result
            )
        )

        db.execute(statement)

        calculation = read_calculation(db, calculation_id, user_id)

        db.commit()

    except (SQLAlchemyError, ValueError):
        db.rollback()
        raise

    return calculation


def delete_calculation(
    db: Session,
    calculation_id: int,
    user_id: int
) -> None:
    """Delete an owned calculation and commit the transaction."""

    try:
        calculation = read_calculation(
            db, calculation_id, user_id, lock=True
        )

        db.delete(calculation)
        db.commit()

    except (SQLAlchemyError, ValueError):
        db.rollback()
        raise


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
