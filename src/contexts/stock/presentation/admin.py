"""
Configuração do Django Admin para StockMovement.
"""

from django.contrib import admin

from contexts.stock.models import StockMovement


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    """Admin para gerenciar movimentações de estoque."""

    list_display = [
        "product",
        "movement_type",
        "quantity",
        "quantity_before",
        "quantity_after",
        "occurred_at",
    ]
    list_filter = ["movement_type", "product", "occurred_at"]
    search_fields = ["product__name", "notes"]
    readonly_fields = [
        "quantity_before",
        "quantity_after",
        "created_at",
        "updated_at",
    ]
    fieldsets = (
        (
            "Informações da movimentação",
            {
                "fields": ("product", "movement_type", "quantity", "occurred_at"),
            },
        ),
        (
            "Rastreamento de quantidade",
            {
                "fields": ("quantity_before", "quantity_after"),
            },
        ),
        (
            "Observações",
            {
                "fields": ("notes",),
                "classes": ("wide",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )
