"""
Testes de integração para casos de uso de produtos.
"""

from decimal import Decimal

import pytest

from contexts.location.models import StockLocation
from contexts.product.application.dtos.product_dtos import (
    CreateProductInput,
    GetProductByIdInput,
    ListProductsInput,
)
from contexts.product.application.use_cases.create_product import (
    CreateProductUseCase,
)
from contexts.product.application.use_cases.get_product_by_id import (
    GetProductByIdUseCase,
)
from contexts.product.application.use_cases.list_products import (
    ListProductsUseCase,
)
from contexts.product.models import Category, Product


@pytest.mark.django_db
class TestCreateProductUseCase:
    """Testes para criação de produtos."""

    def test_should_create_product_with_valid_data(self, category, stock_location):
        """Deve registrar produto válido."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=10,
            unit_price=Decimal("99.99"),
        )

        output = use_case.execute(input_data)

        assert output.id is not None
        assert output.name == "Produto Teste"
        assert output.category == category.name
        assert output.quantity_on_hand == 10
        assert output.unit_price == Decimal("99.99")
        assert output.stock_location is not None

        # Verificar persistência
        product = Product.objects.get(id=output.id)
        assert product.name == "Produto Teste"
        assert product.quantity_on_hand == 10

    def test_should_not_create_product_without_name(self, category, stock_location):
        """Deve rejeitar produto sem nome."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=10,
            unit_price=Decimal("99.99"),
        )

        with pytest.raises(ValueError, match="obrigatório"):
            use_case.execute(input_data)

        assert Product.objects.count() == 0

    def test_should_not_create_product_with_whitespace_name(self, category, stock_location):
        """Deve rejeitar produto com nome em branco."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="   ",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=10,
            unit_price=Decimal("99.99"),
        )

        with pytest.raises(ValueError, match="obrigatório"):
            use_case.execute(input_data)

        assert Product.objects.count() == 0

    def test_should_not_create_product_with_invalid_category(self, stock_location):
        """Deve rejeitar produto com categoria inexistente."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=9999,
            stock_location_id=stock_location.id,
            quantity_on_hand=10,
            unit_price=Decimal("99.99"),
        )

        with pytest.raises(Category.DoesNotExist):
            use_case.execute(input_data)

        assert Product.objects.count() == 0

    def test_should_not_create_product_with_invalid_stock_location(self, category):
        """Deve rejeitar produto com localização inexistente."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=category.id,
            stock_location_id=9999,
            quantity_on_hand=10,
            unit_price=Decimal("99.99"),
        )

        with pytest.raises(StockLocation.DoesNotExist):
            use_case.execute(input_data)

        assert Product.objects.count() == 0

    def test_should_not_create_product_with_negative_quantity(self, category, stock_location):
        """Deve rejeitar produto com quantidade negativa."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=-5,
            unit_price=Decimal("99.99"),
        )

        with pytest.raises(ValueError, match="negativa"):
            use_case.execute(input_data)

        assert Product.objects.count() == 0

    def test_should_not_create_product_with_negative_unit_price(self, category, stock_location):
        """Deve rejeitar produto com preço negativo."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=10,
            unit_price=Decimal("-99.99"),
        )

        with pytest.raises(ValueError, match="negativo"):
            use_case.execute(input_data)

        assert Product.objects.count() == 0

    def test_should_create_product_with_zero_quantity(self, category, stock_location):
        """Deve permitir cadastro com quantidade zero."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=0,
            unit_price=Decimal("99.99"),
        )

        output = use_case.execute(input_data)

        assert output.id is not None
        assert output.quantity_on_hand == 0

    def test_should_create_product_with_zero_unit_price(self, category, stock_location):
        """Deve permitir cadastro com preço zero."""
        use_case = CreateProductUseCase()

        input_data = CreateProductInput(
            name="Produto Teste",
            category_id=category.id,
            stock_location_id=stock_location.id,
            quantity_on_hand=10,
            unit_price=Decimal("0.00"),
        )

        output = use_case.execute(input_data)

        assert output.id is not None
        assert output.unit_price == Decimal("0.00")


@pytest.mark.django_db
class TestGetProductByIdUseCase:
    """Testes para consulta de produtos por ID."""

    def test_should_get_product_by_id(self, product):
        """Deve retornar dados do produto consultado."""
        use_case = GetProductByIdUseCase()

        input_data = GetProductByIdInput(product_id=product.id)

        output = use_case.execute(input_data)

        assert output.id == product.id
        assert output.name == product.name
        assert output.category == product.category.name
        assert output.quantity_on_hand == product.quantity_on_hand
        assert output.unit_price == product.unit_price

    def test_should_raise_error_when_product_does_not_exist(self):
        """Deve retornar erro controlado quando produto não existe."""
        use_case = GetProductByIdUseCase()

        input_data = GetProductByIdInput(product_id=9999)

        with pytest.raises(Product.DoesNotExist):
            use_case.execute(input_data)


@pytest.mark.django_db
class TestListProductsUseCase:
    """Testes para listagem de produtos."""

    def test_should_list_registered_products(self, category, stock_location):
        """Deve retornar lista de produtos cadastrados."""
        # Criar 2 produtos
        product1 = Product.objects.create(
            name="Produto 1",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=10,
            unit_price=Decimal("10.00"),
        )
        product2 = Product.objects.create(
            name="Produto 2",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=20,
            unit_price=Decimal("20.00"),
        )

        use_case = ListProductsUseCase()
        input_data = ListProductsInput()

        output = use_case.execute(input_data)

        assert len(output.items) == 2
        assert output.items[0].name == product1.name
        assert output.items[1].name == product2.name

    def test_should_return_empty_list_when_no_products_registered(self):
        """Deve retornar lista vazia quando não há produtos."""
        use_case = ListProductsUseCase()
        input_data = ListProductsInput()

        output = use_case.execute(input_data)

        assert len(output.items) == 0

    def test_should_return_product_information_in_list(self, category, stock_location):
        """Deve incluir informações principais do produto na listagem."""
        product = Product.objects.create(
            name="Produto Teste",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=15,
            unit_price=Decimal("49.99"),
        )

        use_case = ListProductsUseCase()
        input_data = ListProductsInput()

        output = use_case.execute(input_data)

        assert len(output.items) == 1
        item = output.items[0]
        assert item.id == product.id
        assert item.name == product.name
        assert item.category == category.name
        assert item.quantity_on_hand == 15
        assert item.unit_price == Decimal("49.99")
