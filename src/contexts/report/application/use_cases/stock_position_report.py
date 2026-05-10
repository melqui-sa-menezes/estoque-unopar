"""
Caso de uso para gerar relatório de posição atual do estoque.
"""

from contexts.product.models import Product
from contexts.report.application.dtos.report_dtos import (
    StockPositionItem,
    StockPositionReportOutput,
)


class StockPositionReportUseCase:
    """
    Gera relatório de posição atual do estoque.

    Lista todos os produtos cadastrados com quantidade disponível
    e localização física no depósito.
    """

    def execute(self) -> StockPositionReportOutput:
        """
        Executa o caso de uso de relatório de posição de estoque.

        Returns:
            Relatório com lista de produtos e suas informações
        """
        products = Product.objects.select_related("category", "stock_location").all()

        items = [
            StockPositionItem(
                product_id=product.id,
                product_name=product.name,
                category_name=product.category.name,
                quantity_on_hand=product.quantity_on_hand,
                unit_price=product.unit_price,
                warehouse=product.stock_location.warehouse,
                aisle=product.stock_location.aisle,
                shelf=product.stock_location.shelf,
                position=product.stock_location.position,
            )
            for product in products
        ]

        return StockPositionReportOutput(items=items)
