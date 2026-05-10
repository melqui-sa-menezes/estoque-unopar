"""
Modelo para interface de relatórios no Django Admin.
"""

from django.db import models


class Report(models.Model):
    """Modelo fictício para centralizar interface de relatórios no Admin."""

    class Meta:
        managed = False
        verbose_name = "Relatório"
        verbose_name_plural = "Relatórios"

    def __str__(self) -> str:
        return "Gerador de Relatórios"
