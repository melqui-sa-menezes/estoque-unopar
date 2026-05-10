"""
Modelos de infraestrutura para movimentações de estoque.
"""

from django.db import models


class StockMovement(models.Model):
    """
    Registra cada movimentação de estoque (entrada ou saída de produtos).

    Mantém histórico completo de todas as operações com rastreabilidade,
    incluindo quantidade antes e depois da movimentação.
    """

    class MovementType(models.TextChoices):
        """Tipos de movimentação permitidos."""

        INBOUND = "INBOUND", "Entrada"
        OUTBOUND = "OUTBOUND", "Saída"

    product = models.ForeignKey(
        "product.Product",
        on_delete=models.PROTECT,
        related_name="stock_movements",
    )
    movement_type = models.CharField(
        max_length=10,
        choices=MovementType.choices,
    )
    quantity = models.PositiveIntegerField()
    quantity_before = models.PositiveIntegerField()
    quantity_after = models.PositiveIntegerField()
    notes = models.TextField(blank=True, default="")
    occurred_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Movimentação de Estoque"
        verbose_name_plural = "Movimentações de Estoque"
        ordering = ["-occurred_at"]
        indexes = [
            models.Index(fields=["product", "-occurred_at"]),
        ]

    def __str__(self) -> str:
        return (
            f"{self.product.name} - {self.get_movement_type_display()} "
            f"({self.quantity}) em {self.occurred_at.strftime('%Y-%m-%d %H:%M')}"
        )
