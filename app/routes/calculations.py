"""Authenticated BREAD endpoints for calculation management."""

import logging
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import get_db
from app.auth.tokens import CurrentUser, unauthorized
from app.operations import CalculatorError
from app.schemas import CalculationCreate, CalculationRead
from app.services import (
    CalculationNotFoundError,
    UserNotFoundError,
    browse_calculations,
    create_calculation,
    read_calculation,
    edit_calculation,
    delete_calculation,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/calculations",
    tags=["Calculations"],
    responses={
        401: {"description": "Invalid or missing access token"},
        503: {"description": "Authentication unavailable"},
        500: {"description": "Database operation failed"},
    },
)

DatabaseSession = Annotated[Session, Depends(get_db)]
CalculationID = Annotated[int, Path(gt=0, le=2_147_483_647)]


@contextmanager
def handle_calculation_errors():
    """Translate business and database exceptions into safe API responses."""

    try:
        yield

    except CalculationNotFoundError:
        # The same response hides the existence of another user's record.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        ) from None

    except UserNotFoundError:
        raise unauthorized() from None

    except CalculatorError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Invalid calculation operands or result"
        ) from None

    except SQLAlchemyError:
        logger.error("Calculation database operation failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process calculation"
        ) from None


@router.get("", response_model=list[CalculationRead])
def browse(
    db: DatabaseSession,
    current_user: CurrentUser
):
    """Browse all calculations belonging to the authenticated user."""

    with handle_calculation_errors():
        return browse_calculations(db, current_user.id)


@router.get(
    "/{calculation_id}",
    response_model=CalculationRead,
    responses={404: {"description": "Calculation not found"}},
)
def read(
    calculation_id: CalculationID,
    db: DatabaseSession,
    current_user: CurrentUser
):
    """Retrieve one calculation belonging to the authenticated user."""

    with handle_calculation_errors():
        return read_calculation(db, calculation_id, current_user.id)


@router.put(
    "/{calculation_id}",
    response_model=CalculationRead,
    responses={404: {"description": "Calculation not found"}},
)
def edit(
    calculation_id: CalculationID,
    calculation_data: CalculationCreate,
    db: DatabaseSession,
    current_user: CurrentUser
):
    """Replace the calculation operands and operation; recompute its result."""

    with handle_calculation_errors():
        return edit_calculation(
            db, calculation_id, calculation_data, current_user.id
        )


@router.post(
    "",
    response_model=CalculationRead,
    status_code=status.HTTP_201_CREATED,
)
def add(
    calculation_data: CalculationCreate,
    db: DatabaseSession,
    current_user: CurrentUser
):
    """Create a calculation owned by the authenticated user."""

    with handle_calculation_errors():
        return create_calculation(
            db, calculation_data, current_user.id
        )


@router.delete(
    "/{calculation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses={404: {"description": "Calculation not found"}},
)
def delete(
    calculation_id: CalculationID,
    db: DatabaseSession,
    current_user: CurrentUser
):
    """Delete an owned calculation and return an empty response."""

    with handle_calculation_errors():
        delete_calculation(db, calculation_id, current_user.id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
