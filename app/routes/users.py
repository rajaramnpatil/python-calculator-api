"""API routes for user registration and authentication."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import (
    DuplicateEmailError,
    DuplicateUsernameError,
    authenticate_user,
    create_user,
    get_db
)
from app.schemas import UserCreate, UserLogin, UserRead


logger = logging.getLogger(__name__)

router = APIRouter(tags=["Users"])

DatabaseSession = Annotated[
    Session,
    Depends(get_db)
]


@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED
)
@router.post(
    "/users/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    user_data: UserCreate,
    db: DatabaseSession
):
    """Register a new user securely."""

    try:
        user = create_user(db, user_data)

    except (
        DuplicateUsernameError,
        DuplicateEmailError
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from None

    except IntegrityError as exc:

        if getattr(exc.orig, "pgcode", None) == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username or email already exists"
            ) from None

        logger.error("User registration integrity error")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to register user"
        ) from None

    except SQLAlchemyError:
        logger.error("User registration database error")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to register user"
        ) from None

    logger.info("User registration successful")

    return user


@router.post(
    "/auth/verify",
    response_model=UserRead
)
def verify_credentials(
    credentials: UserLogin,
    db: DatabaseSession
):
    """Verify user credentials securely."""

    try:
        user = authenticate_user(
            db,
            credentials.username,
            credentials.password.get_secret_value()
        )

    except SQLAlchemyError:
        logger.error("Credential verification database error")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to verify credentials"
        ) from None

    if user is None:
        logger.warning("Credential verification failed")

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    logger.info("Credential verification successful")

    return user