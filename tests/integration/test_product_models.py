"""
Testes de integração para modelos de produto e categoria.
"""

from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError

from contexts.location.models import StockLocation
from contexts.product.models import Category, Product


@pytest.mark.django_db
class TestCategory:
    """Testes para o modelo Category."""

    def test_category_creation_with_valid_data(self):
        """Deve criar categoria com dados válidos."""
        category = Category.objects.create(
            name="Tools",
            description="Ferramentas diversas",
        )

        assert category.id is not None
        assert category.name == "Tools"
        assert category.description == "Ferramentas diversas"
        assert category.created_at is not None
        assert category.updated_at is not None

    def test_category_name_must_be_unique(self):
        """Deve rejeitar nome de categoria duplicado."""
        Category.objects.create(name="Unique Name")

        with pytest.raises(IntegrityError):
            Category.objects.create(name="Unique Name")

    def test_category_str_representation(self):
        """Deve retornar nome da categoria como string."""
        category = Category.objects.create(name="Books")
        assert str(category) == "Books"

    def test_category_description_is_optional(self):
        """Deve permitir categoria sem descrição."""
        category = Category.objects.create(name="No Description")
        assert category.description == ""


@pytest.mark.django_db
class TestStockLocation:
    """Testes para o modelo StockLocation."""

    def test_stock_location_creation_with_valid_data(self):
        """Deve criar localização de estoque com dados válidos."""
        location = StockLocation.objects.create(
            warehouse="Main",
            aisle="A",
            shelf="1",
            position="01",
        )

        assert location.id is not None
        assert location.warehouse == "Main"
        assert location.aisle == "A"
        assert location.shelf == "1"
        assert location.position == "01"

    def test_stock_location_str_representation(self):
        """Deve retornar localização formatada como string."""
        location = StockLocation.objects.create(
            warehouse="Warehouse A",
            aisle="B",
            shelf="2",
            position="03",
        )
        assert str(location) == "Warehouse A / B / 2 / 03"


@pytest.mark.django_db
class TestProduct:
    """Testes para o modelo Product."""

    def test_product_creation_with_valid_data(self, category, stock_location):
        """Deve criar produto com dados válidos."""
        product = Product.objects.create(
            name="Test Product",
            description="A test product",
            category=category,
            quantity_on_hand=5,
            unit_price=Decimal("99.99"),
            minimum_stock_level=0,
            maximum_stock_level=100,
            stock_location=stock_location,
        )

        assert product.id is not None
        assert product.name == "Test Product"
        assert product.category == category
        assert product.quantity_on_hand == 5
        assert product.unit_price == Decimal("99.99")
        assert product.stock_location == stock_location

    def test_product_quantity_on_hand_cannot_be_negative(self, category, stock_location):
        """Deve rejeitar produto com quantidade negativa."""
        with pytest.raises(IntegrityError):
            Product.objects.create(
                name="Invalid Product",
                category=category,
                quantity_on_hand=-1,
                unit_price=Decimal("50.00"),
                minimum_stock_level=0,
                maximum_stock_level=100,
                stock_location=stock_location,
            )

    def test_product_unit_price_cannot_be_negative(self, category, stock_location):
        """Deve rejeitar produto com preço negativo."""
        product = Product(
            name="Invalid Price",
            category=category,
            quantity_on_hand=1,
            unit_price=Decimal("-10.00"),
            stock_location=stock_location,
        )

        with pytest.raises(ValidationError):
            product.full_clean()

    def test_product_unit_price_zero_is_valid(self, category, stock_location):
        """Deve aceitar produto com preço zero."""
        product = Product.objects.create(
            name="Free Product",
            category=category,
            quantity_on_hand=100,
            unit_price=Decimal("0.00"),
            minimum_stock_level=0,
            maximum_stock_level=100,
            stock_location=stock_location,
        )

        assert product.unit_price == Decimal("0.00")

    def test_product_quantity_on_hand_zero_is_valid(self, category, stock_location):
        """Deve aceitar produto com quantidade zero."""
        product = Product.objects.create(
            name="Out of Stock",
            category=category,
            quantity_on_hand=0,
            unit_price=Decimal("50.00"),
            minimum_stock_level=0,
            maximum_stock_level=100,
            stock_location=stock_location,
        )

        assert product.quantity_on_hand == 0

    def test_product_str_representation(self, product):
        """Deve retornar nome do produto como string."""
        assert str(product) == "Laptop"

    def test_product_stock_location_query(self, product):
        """Deve permitir consultar localização do produto."""
        assert product.stock_location.warehouse == "Main Warehouse"
        assert product.stock_location.aisle == "A"

    def test_cannot_delete_category_with_products(self, product):
        """Deve impedir exclusão de categoria que tem produtos."""
        with pytest.raises(ProtectedError):
            product.category.delete()

    def test_cannot_delete_stock_location_with_products(self, product):
        """Deve impedir exclusão de localização que tem produtos."""
        with pytest.raises(ProtectedError):
            product.stock_location.delete()

    def test_product_description_is_optional(self, category, stock_location):
        """Deve permitir produto sem descrição."""
        product = Product.objects.create(
            name="No Description Product",
            category=category,
            quantity_on_hand=10,
            unit_price=Decimal("25.00"),
            minimum_stock_level=0,
            maximum_stock_level=100,
            stock_location=stock_location,
        )

        assert product.description == ""

    @pytest.mark.parametrize(
        ("price", "should_fail"),
        [
            (Decimal("0.00"), False),
            (Decimal("0.01"), False),
            (Decimal("1000.00"), False),
            (Decimal("-0.01"), True),
            (Decimal("-100.00"), True),
        ],
        ids=["zero", "one_cent", "thousand", "minus_one_cent", "minus_hundred"],
    )
    def test_product_unit_price_validation(self, price, should_fail, category, stock_location):
        """Deve validar preço unitário corretamente."""
        product = Product(
            name="Price Test",
            category=category,
            quantity_on_hand=1,
            unit_price=price,
            minimum_stock_level=0,
            maximum_stock_level=100,
            stock_location=stock_location,
        )

        if should_fail:
            with pytest.raises(ValidationError):
                product.full_clean()
        else:
            product.full_clean()
            product.save()
            assert Product.objects.filter(pk=product.pk).exists()
