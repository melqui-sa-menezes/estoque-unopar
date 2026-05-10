"""
Data Transfer Objects para movimentações de estoque.
"""

from dataclasses import dataclass
from datetime import datetime

from contexts.stock.infrastructure.models import StockMovement


@dataclass
class CreateStockMovementInput:
    """
    DTO para solicitar criação de movimentação de estoque.
    """

    product_id: int
    movement_type: str
    quantity: int
    notes: str = ""
    occurred_at: datetime | None = None


@dataclass
class CreateStockMovementOutput:
    """
    DTO retornado após criação bem-sucedida de movimentação.
    """

    movement_id: int
    product_id: int
    movement_type: str
    quantity: int
    quantity_before: int
    quantity_after: int
    occurred_at: datetime

    @classmethod
    def from_model(cls, movement: StockMovement) -> CreateStockMovementOutput:
        """Constrói output a partir do model."""
        return cls(
            movement_id=movement.id,
            product_id=movement.product_id,
            movement_type=movement.movement_type,
            quantity=movement.quantity,
            quantity_before=movement.quantity_before,
            quantity_after=movement.quantity_after,
            occurred_at=movement.occurred_at,
        )
