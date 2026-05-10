"""
Testes de integração para movimentações de estoque.
"""

from contextlib import suppress
from datetime import datetime

import pytest
from django.utils.timezone import make_aware

from contexts.stock.application.dtos.stock_movement_dtos import (
    CreateStockMovementInput,
)
from contexts.stock.application.use_cases.create_stock_movement import (
    CreateStockMovementUseCase,
)
from contexts.stock.infrastructure.models import StockMovement


@pytest.mark.django_db
class TestStockMovement:
    """Testes para movimentações de estoque."""

    def test_should_register_inbound_stock_movement(self, product):
        """Deve registrar entrada de estoque e aumentar quantidade."""
        use_case = CreateStockMovementUseCase()
        initial_qty = product.quantity_on_hand

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.INBOUND,
            quantity=5,
            notes="Recebimento de estoque",
        )

        output = use_case.execute(input_data)

        # Verificar output
        assert output.movement_id is not None
        assert output.product_id == product.id
        assert output.movement_type == StockMovement.MovementType.INBOUND
        assert output.quantity == 5
        assert output.quantity_before == initial_qty
        assert output.quantity_after == initial_qty + 5

        # Verificar produto foi atualizado
        product.refresh_from_db()
        assert product.quantity_on_hand == initial_qty + 5

        # Verificar movimentação foi registrada
        movement = StockMovement.objects.get(id=output.movement_id)
        assert movement.quantity_before == initial_qty
        assert movement.quantity_after == initial_qty + 5

    def test_should_register_outbound_stock_movement(self, product):
        """Deve registrar saída de estoque e diminuir quantidade."""
        use_case = CreateStockMovementUseCase()
        initial_qty = product.quantity_on_hand

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.OUTBOUND,
            quantity=3,
            notes="Venda de estoque",
        )

        output = use_case.execute(input_data)

        # Verificar output
        assert output.quantity_before == initial_qty
        assert output.quantity_after == initial_qty - 3

        # Verificar produto foi atualizado
        product.refresh_from_db()
        assert product.quantity_on_hand == initial_qty - 3

    def test_should_not_register_outbound_when_stock_is_insufficient(self, product):
        """Deve rejeitar saída maior que estoque disponível."""
        use_case = CreateStockMovementUseCase()
        initial_qty = product.quantity_on_hand

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.OUTBOUND,
            quantity=initial_qty + 5,  # Mais do que tem
        )

        with pytest.raises(ValueError, match="Estoque insuficiente"):
            use_case.execute(input_data)

        # Verificar que nada foi alterado
        product.refresh_from_db()
        assert product.quantity_on_hand == initial_qty
        assert StockMovement.objects.filter(product=product).count() == 0

    def test_should_not_register_stock_movement_with_zero_quantity(self, product):
        """Deve rejeitar movimentação com quantidade zero."""
        use_case = CreateStockMovementUseCase()

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.INBOUND,
            quantity=0,
        )

        with pytest.raises(ValueError, match="maior que zero"):
            use_case.execute(input_data)

    def test_should_not_register_stock_movement_with_negative_quantity(self, product):
        """Deve rejeitar movimentação com quantidade negativa."""
        use_case = CreateStockMovementUseCase()

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.INBOUND,
            quantity=-5,
        )

        with pytest.raises(ValueError, match="maior que zero"):
            use_case.execute(input_data)

    def test_should_store_quantity_before_and_quantity_after(self, product):
        """Deve registrar saldo antes e depois da movimentação."""
        use_case = CreateStockMovementUseCase()
        initial_qty = product.quantity_on_hand

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.INBOUND,
            quantity=7,
        )

        output = use_case.execute(input_data)

        # Verificar saldos
        assert output.quantity_before == initial_qty
        assert output.quantity_after == initial_qty + 7

        # Verificar no model
        movement = StockMovement.objects.get(id=output.movement_id)
        assert movement.quantity_before == initial_qty
        assert movement.quantity_after == initial_qty + 7

    def test_should_keep_product_quantity_unchanged_when_movement_fails(self, product):
        """Deve manter quantidade inalterada se movimentação falhar."""
        use_case = CreateStockMovementUseCase()
        initial_qty = product.quantity_on_hand

        # Tentar saída maior que estoque
        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.OUTBOUND,
            quantity=initial_qty + 100,
        )

        with suppress(ValueError):
            use_case.execute(input_data)

        # Verificar transação foi revertida
        product.refresh_from_db()
        assert product.quantity_on_hand == initial_qty

    def test_should_register_movement_with_custom_occurred_at(self, product):
        """Deve permitir registrar movimentação com data customizada."""
        use_case = CreateStockMovementUseCase()
        custom_time = make_aware(datetime(2024, 1, 15, 10, 30, 0))

        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.INBOUND,
            quantity=2,
            occurred_at=custom_time,
        )

        output = use_case.execute(input_data)

        # Verificar que a hora customizada foi usada
        movement = StockMovement.objects.get(id=output.movement_id)
        assert movement.occurred_at == custom_time

    def test_should_list_movements_for_product(self, product):
        """Deve retornar histórico de movimentações do produto."""
        use_case = CreateStockMovementUseCase()

        # Criar 2 movimentações
        for i in range(2):
            input_data = CreateStockMovementInput(
                product_id=product.id,
                movement_type=StockMovement.MovementType.INBOUND,
                quantity=i + 1,
            )
            use_case.execute(input_data)

        # Verificar histórico
        movements = StockMovement.objects.filter(product=product)
        assert movements.count() == 2
        assert all(m.product == product for m in movements)

    def test_should_prevent_product_deletion_with_movements(self, product):
        """Deve impedir deletar produto que tem movimentações."""
        use_case = CreateStockMovementUseCase()

        # Criar movimentação
        input_data = CreateStockMovementInput(
            product_id=product.id,
            movement_type=StockMovement.MovementType.INBOUND,
            quantity=1,
        )
        use_case.execute(input_data)

        # Tentar deletar produto deve falhar
        from django.db.models import ProtectedError

        with pytest.raises(ProtectedError):
            product.delete()
