
"""SQLAlchemy Calculation model."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    String,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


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

    result: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
