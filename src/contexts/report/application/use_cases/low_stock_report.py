"""
Caso de uso para gerar relatório de produtos com estoque baixo.
"""

from django.db import models

from contexts.product.models import Product
from contexts.report.application.dtos.report_dtos import (
    LowStockItem,
    LowStockReportOutput,
)


class LowStockReportUseCase:
    """
    Gera relatório de produtos com estoque baixo.

    Lista produtos onde a quantidade em mão está abaixo ou igual
    ao limite mínimo definido.
    """

    def execute(self) -> LowStockReportOutput:
        """
        Executa o caso de uso de relatório de estoque baixo.

        Returns:
            Relatório com lista de produtos com estoque baixo
        """
        products = (
            Product.objects.filter(quantity_on_hand__lte=models.F("minimum_stock_level"))
            .select_related("stock_location")
            .all()
        )

        items = [
            LowStockItem(
                product_id=product.id,
                product_name=product.name,
                quantity_on_hand=product.quantity_on_hand,
                minimum_stock_level=product.minimum_stock_level,
                stock_location=f"{product.stock_location.warehouse}/{product.stock_location.aisle}/{product.stock_location.shelf}",
            )
            for product in products
        ]

        return LowStockReportOutput(items=items)
