"""
Modelos de infraestrutura para produtos e categorias.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models


class Category(models.Model):
    """
    Representa uma categoria de produto.

    Agrupa produtos em categorias lógicas para facilitar
    buscas, filtragem e organização do catálogo.
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    """
    Representa um produto no inventário.

    Contém informações de identificação, preço e localização
    física no depósito. Quantidade em estoque é rastreada
    através do campo quantity_on_hand.

    Validações:
    - quantity_on_hand >= 0 (campo PositiveIntegerField)
    - unit_price >= 0 (validado em clean())
    """

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )
    quantity_on_hand = models.PositiveIntegerField(default=0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_location = models.ForeignKey(
        "location.StockLocation",
        on_delete=models.PROTECT,
        related_name="products",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(unit_price__gte=0),
                name="product_unit_price_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        """
        Valida os campos do produto.

        Verifica se unit_price é não-negativo e levanta ValidationError
        se a validação falhar. Isso garante feedback claro no Django Admin.
        """
        super().clean()
        if self.unit_price < Decimal("0"):
            raise ValidationError({"unit_price": "O preço unitário não pode ser negativo."})
