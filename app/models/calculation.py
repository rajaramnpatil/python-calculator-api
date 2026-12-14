
"""SQLAlchemy Calculation model."""

from typing import TYPE_CHECKING
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    String,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User

class Calculation(Base):
    """Represents a calculation in the database."""

    __tablename__ = "calculations"

    __table_args__ = (
        CheckConstraint(
            "type IN ('add', 'subtract', 'multiply', 'divide')",
            name="ck_calculation_valid_type"
        ),
        CheckConstraint(
            "type != 'divide' OR b != 0",
            name="ck_calculation_nonzero_divisor"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
    ForeignKey("users.id"),
    nullable=False,
    index=True
    )

    a: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    b: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    __mapper_args__ = {
    "polymorphic_on": type,
    "polymorphic_abstract": True
    }

    result: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    user: Mapped["User"] = relationship(
    back_populates="calculations"
    )


class Add(Calculation):
    """Represents an addition calculation."""

    __mapper_args__ = {
        "polymorphic_identity": "add"
    }


class Subtract(Calculation):
    """Represents a subtraction calculation."""

    __mapper_args__ = {
        "polymorphic_identity": "subtract"
    }


class Multiply(Calculation):
    """Represents a multiplication calculation."""

    __mapper_args__ = {
        "polymorphic_identity": "multiply"
    }


class Divide(Calculation):
    """Represents a division calculation."""

    __mapper_args__ = {
        "polymorphic_identity": "divide"
    }
