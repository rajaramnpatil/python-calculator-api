
"""Factory for creating polymorphic calculation models."""

from app.models import (
    Calculation,
    Add,
    Subtract,
    Multiply,
    Divide
)

from app.operations import calculate
from app.schemas import CalculationCreate


class CalculationFactory:
    """Create calculation objects based on operation type."""

    _models: dict[str, type[Calculation]] = {
        "add": Add,
        "subtract": Subtract,
        "multiply": Multiply,
        "divide": Divide
    }

    @classmethod
    def create(
        cls,
        data: CalculationCreate,
        user_id: int
    ) -> Calculation:
        """Create a calculation with its computed result."""

        result = calculate(
            data.type,
            data.a,
            data.b
        )

        model = cls._models[data.type]

        return model(
            user_id=user_id,
            a=data.a,
            b=data.b,
            result=result
        )
