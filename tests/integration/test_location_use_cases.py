"""
Testes de integração para casos de uso de localização de produtos.
"""

import pytest

from contexts.location.application.dtos.location_dtos import (
    GetProductLocationInput,
    UpdateProductLocationInput,
)
from contexts.location.application.use_cases.get_product_location import (
    GetProductLocationUseCase,
)
from contexts.location.application.use_cases.update_product_location import (
    UpdateProductLocationUseCase,
)
from contexts.location.models import StockLocation
from contexts.product.models import Product


@pytest.mark.django_db
class TestGetProductLocationUseCase:
    """Testes para consulta de localização de produto."""

    def test_should_get_product_location(self, product):
        """Deve retornar localização correta do produto."""
        use_case = GetProductLocationUseCase()

        input_data = GetProductLocationInput(product_id=product.id)

        output = use_case.execute(input_data)

        assert output.product_id == product.id
        assert output.product_name == product.name
        assert output.stock_location_id == product.stock_location.id
        assert output.warehouse == product.stock_location.warehouse
        assert output.aisle == product.stock_location.aisle
        assert output.shelf == product.stock_location.shelf
        assert output.position == product.stock_location.position

    def test_should_raise_error_when_product_does_not_exist(self):
        """Deve retornar erro quando produto não existe."""
        use_case = GetProductLocationUseCase()

        input_data = GetProductLocationInput(product_id=9999)

        with pytest.raises(Product.DoesNotExist):
            use_case.execute(input_data)


@pytest.mark.django_db
class TestUpdateProductLocationUseCase:
    """Testes para atualização de localização de produto."""

    def test_should_update_product_location(self, product, second_stock_location):
        """Deve atualizar localização do produto."""
        use_case = UpdateProductLocationUseCase()
        initial_location_id = product.stock_location.id

        input_data = UpdateProductLocationInput(
            product_id=product.id,
            new_stock_location_id=second_stock_location.id,
        )

        output = use_case.execute(input_data)

        # Verificar output
        assert output.product_id == product.id
        assert output.product_name == product.name
        assert output.previous_stock_location_id == initial_location_id
        assert output.new_stock_location_id == second_stock_location.id
        assert output.new_warehouse == second_stock_location.warehouse
        assert output.new_aisle == second_stock_location.aisle
        assert output.new_shelf == second_stock_location.shelf
        assert output.new_position == second_stock_location.position

        # Verificar persistência
        product.refresh_from_db()
        assert product.stock_location.id == second_stock_location.id

    def test_should_return_updated_location_when_product_is_queried(
        self, product, second_stock_location
    ):
        """Deve retornar localização atualizada ao consultar depois."""
        # Atualizar localização
        update_use_case = UpdateProductLocationUseCase()
        update_input = UpdateProductLocationInput(
            product_id=product.id,
            new_stock_location_id=second_stock_location.id,
        )
        update_use_case.execute(update_input)

        # Consultar localização atualizada
        get_use_case = GetProductLocationUseCase()
        get_input = GetProductLocationInput(product_id=product.id)

        output = get_use_case.execute(get_input)

        assert output.stock_location_id == second_stock_location.id
        assert output.warehouse == second_stock_location.warehouse

    def test_should_not_update_location_when_product_does_not_exist(self, second_stock_location):
        """Deve rejeitar atualização se produto não existe."""
        use_case = UpdateProductLocationUseCase()

        input_data = UpdateProductLocationInput(
            product_id=9999,
            new_stock_location_id=second_stock_location.id,
        )

        with pytest.raises(Product.DoesNotExist):
            use_case.execute(input_data)

    def test_should_not_update_product_with_invalid_stock_location(self, product):
        """Deve rejeitar atualização com localização inexistente."""
        use_case = UpdateProductLocationUseCase()

        input_data = UpdateProductLocationInput(
            product_id=product.id,
            new_stock_location_id=9999,
        )

        with pytest.raises(StockLocation.DoesNotExist):
            use_case.execute(input_data)

        # Verificar que localização não foi alterada
        product.refresh_from_db()
        assert product.stock_location.id != 9999

    def test_should_keep_previous_stock_location_registered_after_update(
        self, product, second_stock_location
    ):
        """Deve registrar localização anterior na atualização."""
        initial_location = product.stock_location
        use_case = UpdateProductLocationUseCase()

        input_data = UpdateProductLocationInput(
            product_id=product.id,
            new_stock_location_id=second_stock_location.id,
        )

        output = use_case.execute(input_data)

        assert output.previous_stock_location_id == initial_location.id
        assert output.previous_warehouse == initial_location.warehouse
        assert output.previous_aisle == initial_location.aisle
        assert output.previous_shelf == initial_location.shelf
        assert output.previous_position == initial_location.position
