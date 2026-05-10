"""
Caso de uso para registrar movimentações de estoque.
"""

from django.db import transaction
from django.utils.timezone import now

from contexts.product.models import Product
from contexts.stock.application.dtos.stock_movement_dtos import (
    CreateStockMovementInput,
    CreateStockMovementOutput,
)
from contexts.stock.infrastructure.models import StockMovement


class CreateStockMovementUseCase:
    """
    Registra movimentação de estoque de forma atômica.

    Garante que quantidade do produto e registro de movimentação sejam
    atualizados juntos, mantendo consistência dos dados.
    """

    @transaction.atomic
    def execute(self, input_data: CreateStockMovementInput) -> CreateStockMovementOutput:
        """
        Executa o caso de uso de criar movimentação de estoque.

        Valida entrada/saída, atualiza quantidade do produto e registra
        movimento no histórico em uma transação atômica.

        Args:
            input_data: dados da movimentação

        Raises:
            ValueError: se quantidade <= 0 ou saída > disponível
            Product.DoesNotExist: se produto não existe
        """
        # Buscar produto
        product = Product.objects.get(id=input_data.product_id)

        # Validar quantidade
        if input_data.quantity <= 0:
            raise ValueError("Quantidade da movimentação deve ser maior que zero.")

        # Guardar saldo anterior
        quantity_before = product.quantity_on_hand

        # Calcular novo saldo baseado no tipo de movimentação
        if input_data.movement_type == StockMovement.MovementType.INBOUND:
            quantity_after = quantity_before + input_data.quantity
        elif input_data.movement_type == StockMovement.MovementType.OUTBOUND:
            # Validar se há estoque suficiente
            if input_data.quantity > quantity_before:
                raise ValueError(
                    f"Estoque insuficiente. Disponível: {quantity_before}, "
                    f"solicitado: {input_data.quantity}"
                )
            quantity_after = quantity_before - input_data.quantity
        else:
            raise ValueError(f"Tipo de movimentação inválido: {input_data.movement_type}")

        # Atualizar quantidade do produto
        product.quantity_on_hand = quantity_after
        product.save(update_fields=["quantity_on_hand", "updated_at"])

        # Registrar movimentação no histórico
        movement = StockMovement.objects.create(
            product=product,
            movement_type=input_data.movement_type,
            quantity=input_data.quantity,
            quantity_before=quantity_before,
            quantity_after=quantity_after,
            notes=input_data.notes,
            occurred_at=input_data.occurred_at or now(),
        )

        return CreateStockMovementOutput.from_model(movement)
