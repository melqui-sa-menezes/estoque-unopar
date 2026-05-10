"""
Data Transfer Objects para casos de uso de produtos.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from contexts.product.models import Product


@dataclass
class CreateProductInput:
    """
    DTO para solicitar criação de produto.
    """

    name: str
    category_id: int
    stock_location_id: int
    quantity_on_hand: int
    unit_price: Decimal


@dataclass
class CreateProductOutput:
    """
    DTO retornado após criação bem-sucedida de produto.
    """

    id: int
    name: str
    category: str
    quantity_on_hand: int
    unit_price: Decimal
    stock_location: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, product: Product) -> CreateProductOutput:
        """Constrói output a partir do model."""
        return cls(
            id=product.id,
            name=product.name,
            category=product.category.name,
            quantity_on_hand=product.quantity_on_hand,
            unit_price=product.unit_price,
            stock_location=f"{product.stock_location.warehouse}/{product.stock_location.aisle}/{product.stock_location.shelf}",
            created_at=product.created_at,
            updated_at=product.updated_at,
        )


@dataclass
class GetProductByIdInput:
    """
    DTO para solicitar consulta de produto por identificador.
    """

    product_id: int


@dataclass
class GetProductByIdOutput:
    """
    DTO retornado após consulta bem-sucedida de produto.
    """

    id: int
    name: str
    category: str
    quantity_on_hand: int
    unit_price: Decimal
    stock_location: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, product: Product) -> GetProductByIdOutput:
        """Constrói output a partir do model."""
        return cls(
            id=product.id,
            name=product.name,
            category=product.category.name,
            quantity_on_hand=product.quantity_on_hand,
            unit_price=product.unit_price,
            stock_location=f"{product.stock_location.warehouse}/{product.stock_location.aisle}/{product.stock_location.shelf}",
            created_at=product.created_at,
            updated_at=product.updated_at,
        )


@dataclass
class ListProductsInput:
    """
    DTO para solicitar listagem de produtos.
    """

    pass


@dataclass
class ProductListItem:
    """
    Representa um produto na listagem.
    """

    id: int
    name: str
    category: str
    quantity_on_hand: int
    unit_price: Decimal
    stock_location: str

    @classmethod
    def from_model(cls, product: Product) -> ProductListItem:
        """Constrói item a partir do model."""
        return cls(
            id=product.id,
            name=product.name,
            category=product.category.name,
            quantity_on_hand=product.quantity_on_hand,
            unit_price=product.unit_price,
            stock_location=f"{product.stock_location.warehouse}/{product.stock_location.aisle}/{product.stock_location.shelf}",
        )


@dataclass
class ListProductsOutput:
    """
    DTO retornado após listagem de produtos.
    """

    items: list[ProductListItem]
