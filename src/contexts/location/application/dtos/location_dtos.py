"""
Data Transfer Objects para casos de uso de localização de produtos.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from contexts.product.models import Product


@dataclass
class GetProductLocationInput:
    """
    DTO para solicitar consulta de localização de um produto.
    """

    product_id: int


@dataclass
class GetProductLocationOutput:
    """
    DTO retornado após consulta de localização do produto.
    """

    product_id: int
    product_name: str
    stock_location_id: int
    warehouse: str
    aisle: str
    shelf: str
    position: str

    @classmethod
    def from_product(cls, product: Product) -> GetProductLocationOutput:
        """Constrói output a partir do modelo Product."""
        return cls(
            product_id=product.id,
            product_name=product.name,
            stock_location_id=product.stock_location.id,
            warehouse=product.stock_location.warehouse,
            aisle=product.stock_location.aisle,
            shelf=product.stock_location.shelf,
            position=product.stock_location.position,
        )


@dataclass
class UpdateProductLocationInput:
    """
    DTO para solicitar atualização de localização de um produto.
    """

    product_id: int
    new_stock_location_id: int


@dataclass
class UpdateProductLocationOutput:
    """
    DTO retornado após atualização de localização do produto.
    """

    product_id: int
    product_name: str
    previous_stock_location_id: int
    previous_warehouse: str
    previous_aisle: str
    previous_shelf: str
    previous_position: str
    new_stock_location_id: int
    new_warehouse: str
    new_aisle: str
    new_shelf: str
    new_position: str

    @classmethod
    def from_product(
        cls, product: Product, previous_location_id: int
    ) -> UpdateProductLocationOutput:
        """Constrói output a partir do modelo Product."""
        from contexts.location.models import StockLocation

        previous_location = StockLocation.objects.get(id=previous_location_id)

        return cls(
            product_id=product.id,
            product_name=product.name,
            previous_stock_location_id=previous_location.id,
            previous_warehouse=previous_location.warehouse,
            previous_aisle=previous_location.aisle,
            previous_shelf=previous_location.shelf,
            previous_position=previous_location.position,
            new_stock_location_id=product.stock_location.id,
            new_warehouse=product.stock_location.warehouse,
            new_aisle=product.stock_location.aisle,
            new_shelf=product.stock_location.shelf,
            new_position=product.stock_location.position,
        )
