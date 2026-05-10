"""
Modelos de infraestrutura para localização de estoque.
"""

from django.db import models


class StockLocation(models.Model):
    """
    Representa uma localização física no depósito.

    Permite identificar exatamente onde um produto está armazenado através de:
    - warehouse: nome/identificador do armazém
    - aisle: corredor
    - shelf: prateleira
    - position: posição na prateleira
    """

    warehouse = models.CharField(max_length=100)
    aisle = models.CharField(max_length=20)
    shelf = models.CharField(max_length=20)
    position = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Localização de Estoque"
        verbose_name_plural = "Localizações de Estoque"
        ordering = ["warehouse", "aisle", "shelf", "position"]

    def __str__(self) -> str:
        return f"{self.warehouse} / {self.aisle} / {self.shelf} / {self.position}"
