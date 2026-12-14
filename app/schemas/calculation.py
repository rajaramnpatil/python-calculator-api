
"""Pydantic schemas for calculation management."""

from datetime import datetime
from typing import Self

from pydantic import field_validator, model_validator

from app.operations import OPERATIONS, validate_operand
from app.schemas.base import BaseSchema


class CalculationCreate(BaseSchema):
    """Schema for creating a new calculation."""

    a: float
    b: float
    type: str

    @field_validator("a", "b", mode="before")
    @classmethod
    def validate_operands(cls, value) -> float:
        """Validate numeric calculation operands."""

        return validate_operand(value)

    @field_validator("type", mode="before")
    @classmethod
    def validate_calculation_type(cls, value):
        """Normalize and validate the calculation type."""

        if not isinstance(value, str):
            raise ValueError(
                "Calculation type must be a string"
            )

        operation = value.strip().lower()

        if operation == "sub":
            operation = "subtract"

        if operation not in OPERATIONS:
            raise ValueError(
                f"Unsupported calculation type: {operation}"
            )

        return operation

    @model_validator(mode="after")
    def validate_division(self) -> Self:
        """Prevent division by zero."""

        if self.type == "divide" and self.b == 0:
            raise ValueError(
                "Cannot divide by zero"
            )

        return self


class CalculationRead(BaseSchema):
    """Schema for returning calculation information."""

    id: int
    user_id: int
    a: float
    b: float
    type: str
    result: float
    created_at: datetime
