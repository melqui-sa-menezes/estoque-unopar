"""
Caso de uso para gerar relatório de movimentações de estoque.
"""

from contexts.report.application.dtos.report_dtos import (
    StockMovementItem,
    StockMovementReportInput,
    StockMovementReportOutput,
)
from contexts.stock.infrastructure.models import StockMovement


class StockMovementReportUseCase:
    """
    Gera relatório de movimentações de estoque.

    Lista entradas e saídas registradas, com opção de filtrar
    por produto específico.
    """

    def execute(self, input_data: StockMovementReportInput) -> StockMovementReportOutput:
        """
        Executa o caso de uso de relatório de movimentações.

        Args:
            input_data: parâmetros do relatório (filtro opcional por product_id)

        Returns:
            Relatório com lista de movimentações
        """
        query = StockMovement.objects.select_related("product").all()

        if input_data.product_id is not None:
            query = query.filter(product_id=input_data.product_id)

        movements = query.order_by("-occurred_at")

        items = [
            StockMovementItem(
                movement_id=movement.id,
                product_id=movement.product_id,
                product_name=movement.product.name,
                movement_type=movement.movement_type,
                quantity=movement.quantity,
                quantity_before=movement.quantity_before,
                quantity_after=movement.quantity_after,
                occurred_at=movement.occurred_at,
                notes=movement.notes,
            )
            for movement in movements
        ]

        return StockMovementReportOutput(items=items)
