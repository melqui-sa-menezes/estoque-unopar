"""
Caso de uso para gerar relatório de produtos com excesso de estoque.
"""

from django.db import models

from contexts.product.models import Product
from contexts.report.application.dtos.report_dtos import (
    ExcessStockItem,
    ExcessStockReportOutput,
)


class ExcessStockReportUseCase:
    """
    Gera relatório de produtos com excesso de estoque.

    Lista produtos onde a quantidade em mão está acima ou igual
    ao limite máximo definido.
    """

    def execute(self) -> ExcessStockReportOutput:
        """
        Executa o caso de uso de relatório de excesso de estoque.

        Returns:
            Relatório com lista de produtos com excesso de estoque
        """
        products = (
            Product.objects.filter(quantity_on_hand__gte=models.F("maximum_stock_level"))
            .select_related("stock_location")
            .all()
        )

        items = [
            ExcessStockItem(
                product_id=product.id,
                product_name=product.name,
                quantity_on_hand=product.quantity_on_hand,
                maximum_stock_level=product.maximum_stock_level,
                stock_location=f"{product.stock_location.warehouse}/{product.stock_location.aisle}/{product.stock_location.shelf}",
            )
            for product in products
        ]

        return ExcessStockReportOutput(items=items)
