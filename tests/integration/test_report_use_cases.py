"""
Testes de integração para casos de uso de relatórios.
"""

from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from contexts.product.models import Product
from contexts.report.application.dtos.report_dtos import StockMovementReportInput
from contexts.report.application.use_cases.excess_stock_report import (
    ExcessStockReportUseCase,
)
from contexts.report.application.use_cases.low_stock_report import (
    LowStockReportUseCase,
)
from contexts.report.application.use_cases.stock_movement_report import (
    StockMovementReportUseCase,
)
from contexts.report.application.use_cases.stock_position_report import (
    StockPositionReportUseCase,
)
from contexts.stock.application.dtos.stock_movement_dtos import (
    CreateStockMovementInput,
)
from contexts.stock.application.use_cases.create_stock_movement import (
    CreateStockMovementUseCase,
)
from contexts.stock.infrastructure.models import StockMovement


@pytest.mark.django_db
class TestStockPositionReportUseCase:
    """Testes para relatório de posição de estoque."""

    def test_should_generate_stock_position_report(self, product):
        """Deve gerar relatório de posição atual do estoque."""
        use_case = StockPositionReportUseCase()

        output = use_case.execute()

        assert len(output.items) >= 1
        item = output.items[0]
        assert item.product_id == product.id
        assert item.product_name == product.name
        assert item.quantity_on_hand == product.quantity_on_hand
        assert item.category_name == product.category.name

    def test_should_include_location_in_stock_position_report(self, product):
        """Deve incluir localização no relatório de posição."""
        use_case = StockPositionReportUseCase()

        output = use_case.execute()

        item = output.items[0]
        assert item.warehouse == product.stock_location.warehouse
        assert item.aisle == product.stock_location.aisle
        assert item.shelf == product.stock_location.shelf
        assert item.position == product.stock_location.position


@pytest.mark.django_db
class TestLowStockReportUseCase:
    """Testes para relatório de estoque baixo."""

    def test_should_include_product_in_low_stock_report(self, category, stock_location):
        """Deve incluir produto com estoque abaixo do limite mínimo."""
        # Criar produto com estoque baixo
        product = Product.objects.create(
            name="Low Stock Product",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=3,
            unit_price=Decimal("50.00"),
            minimum_stock_level=5,
            maximum_stock_level=100,
        )

        use_case = LowStockReportUseCase()
        output = use_case.execute()

        assert len(output.items) >= 1
        item = next((item for item in output.items if item.product_id == product.id), None)
        assert item is not None
        assert item.quantity_on_hand == 3
        assert item.minimum_stock_level == 5

    def test_should_not_include_product_with_enough_stock_in_low_stock_report(self, product):
        """Não deve incluir produto com estoque acima do limite mínimo."""
        use_case = LowStockReportUseCase()
        output = use_case.execute()

        # Produto fixture tem qty=10 e min=5, não deve aparecer
        item = next((item for item in output.items if item.product_id == product.id), None)
        assert item is None

    def test_should_return_empty_low_stock_report_when_no_product_matches(self):
        """Deve retornar lista vazia quando nenhum produto tem estoque baixo."""
        use_case = LowStockReportUseCase()
        output = use_case.execute()

        assert len(output.items) == 0


@pytest.mark.django_db
class TestExcessStockReportUseCase:
    """Testes para relatório de excesso de estoque."""

    def test_should_include_product_in_excess_stock_report(self, category, stock_location):
        """Deve incluir produto com estoque acima do limite máximo."""
        # Criar produto com excesso de estoque
        product = Product.objects.create(
            name="Excess Stock Product",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=120,
            unit_price=Decimal("50.00"),
            minimum_stock_level=10,
            maximum_stock_level=100,
        )

        use_case = ExcessStockReportUseCase()
        output = use_case.execute()

        assert len(output.items) >= 1
        item = next((item for item in output.items if item.product_id == product.id), None)
        assert item is not None
        assert item.quantity_on_hand == 120
        assert item.maximum_stock_level == 100

    def test_should_not_include_product_within_limit_in_excess_stock_report(self, product):
        """Não deve incluir produto dentro dos limites de estoque."""
        use_case = ExcessStockReportUseCase()
        output = use_case.execute()

        # Produto fixture tem qty=10 e max=50, não deve aparecer
        item = next((item for item in output.items if item.product_id == product.id), None)
        assert item is None

    def test_should_return_empty_excess_stock_report_when_no_product_matches(self):
        """Deve retornar lista vazia quando nenhum produto tem excesso."""
        use_case = ExcessStockReportUseCase()
        output = use_case.execute()

        assert len(output.items) == 0


@pytest.mark.django_db
class TestStockMovementReportUseCase:
    """Testes para relatório de movimentações de estoque."""

    def test_should_generate_stock_movement_report(self, product):
        """Deve gerar relatório de movimentações."""
        # Criar movimentação
        move_use_case = CreateStockMovementUseCase()
        move_use_case.execute(
            CreateStockMovementInput(
                product_id=product.id,
                movement_type=StockMovement.MovementType.INBOUND,
                quantity=5,
            )
        )

        report_use_case = StockMovementReportUseCase()
        output = report_use_case.execute(StockMovementReportInput())

        assert len(output.items) == 1
        item = output.items[0]
        assert item.product_id == product.id
        assert item.product_name == product.name
        assert item.movement_type == StockMovement.MovementType.INBOUND
        assert item.quantity == 5

    def test_should_generate_stock_movement_report_for_specific_product(
        self, category, stock_location
    ):
        """Deve filtrar movimentações de um produto específico."""
        # Criar 2 produtos com movimentações
        product1 = Product.objects.create(
            name="Product 1",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=10,
            unit_price=Decimal("100.00"),
            minimum_stock_level=5,
            maximum_stock_level=50,
        )
        product2 = Product.objects.create(
            name="Product 2",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=20,
            unit_price=Decimal("200.00"),
            minimum_stock_level=5,
            maximum_stock_level=100,
        )

        # Criar movimentações para ambos
        move_use_case = CreateStockMovementUseCase()
        move_use_case.execute(
            CreateStockMovementInput(
                product_id=product1.id,
                movement_type=StockMovement.MovementType.INBOUND,
                quantity=3,
            )
        )
        move_use_case.execute(
            CreateStockMovementInput(
                product_id=product2.id,
                movement_type=StockMovement.MovementType.INBOUND,
                quantity=5,
            )
        )

        # Gerar relatório para product1 apenas
        report_use_case = StockMovementReportUseCase()
        output = report_use_case.execute(StockMovementReportInput(product_id=product1.id))

        assert len(output.items) == 1
        assert output.items[0].product_id == product1.id
        assert output.items[0].quantity == 3


@pytest.mark.django_db
class TestProductStockLevelValidation:
    """Testes para validação dos limites de estoque."""

    def test_should_not_allow_maximum_stock_level_less_than_or_equal_minimum(
        self, category, stock_location
    ):
        """Não deve permitir max_level <= min_level."""
        product = Product(
            name="Invalid Product",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=10,
            unit_price=Decimal("100.00"),
            minimum_stock_level=50,
            maximum_stock_level=50,  # Equal to minimum
        )

        with pytest.raises(ValidationError, match="limite máximo"):
            product.full_clean()
