"""
Fixtures globais para testes com pytest-django.
"""

from decimal import Decimal

import pytest

from contexts.location.models import StockLocation
from contexts.product.models import Category, Product


@pytest.fixture
def stock_location(db):
    """Cria uma localização de estoque padrão."""
    return StockLocation.objects.create(
        warehouse="Main Warehouse",
        aisle="A",
        shelf="1",
        position="01",
    )


@pytest.fixture
def second_stock_location(db):
    """Cria uma localização alternativa de estoque para testes de atualização."""
    return StockLocation.objects.create(
        warehouse="Secondary Warehouse",
        aisle="B",
        shelf="2",
        position="05",
    )


@pytest.fixture
def category(db):
    """Cria uma categoria padrão."""
    return Category.objects.create(
        name="Electronics",
        description="Produtos eletrônicos",
    )


@pytest.fixture
def product(db, category, stock_location):
    """Cria um produto válido."""
    return Product.objects.create(
        name="Laptop",
        description="Laptop para desenvolvimento",
        category=category,
        quantity_on_hand=10,
        unit_price=Decimal("1500.00"),
        minimum_stock_level=5,
        maximum_stock_level=50,
        stock_location=stock_location,
    )
