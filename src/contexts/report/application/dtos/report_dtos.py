"""
Data Transfer Objects para relatórios de estoque.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class StockPositionItem:
    """
    Representa um item no relatório de posição de estoque.
    """

    product_id: int
    product_name: str
    category_name: str
    quantity_on_hand: int
    unit_price: Decimal
    warehouse: str
    aisle: str
    shelf: str
    position: str


@dataclass
class StockPositionReportOutput:
    """
    Relatório de posição atual do estoque.
    """

    items: list[StockPositionItem]


@dataclass
class LowStockItem:
    """
    Representa um item no relatório de estoque baixo.
    """

    product_id: int
    product_name: str
    quantity_on_hand: int
    minimum_stock_level: int
    stock_location: str


@dataclass
class LowStockReportOutput:
    """
    Relatório de produtos com estoque baixo.
    """

    items: list[LowStockItem]


@dataclass
class ExcessStockItem:
    """
    Representa um item no relatório de excesso de estoque.
    """

    product_id: int
    product_name: str
    quantity_on_hand: int
    maximum_stock_level: int
    stock_location: str


@dataclass
class ExcessStockReportOutput:
    """
    Relatório de produtos com excesso de estoque.
    """

    items: list[ExcessStockItem]


@dataclass
class StockMovementItem:
    """
    Representa um item no relatório de movimentações.
    """

    movement_id: int
    product_id: int
    product_name: str
    movement_type: str
    quantity: int
    quantity_before: int
    quantity_after: int
    occurred_at: datetime
    notes: str


@dataclass
class StockMovementReportInput:
    """
    DTO para solicitar relatório de movimentações com filtro opcional por produto.
    """

    product_id: int | None = None


@dataclass
class StockMovementReportOutput:
    """
    Relatório de movimentações de estoque.
    """

    items: list[StockMovementItem]
