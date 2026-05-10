"""
Configuração do Django Admin para StockLocation.
"""

from django.contrib import admin

from contexts.location.models import StockLocation


@admin.register(StockLocation)
class StockLocationAdmin(admin.ModelAdmin):
    """Admin para gerenciar localizações de estoque."""

    list_display = ["warehouse", "aisle", "shelf", "position", "created_at"]
    list_filter = ["warehouse"]
    search_fields = ["warehouse", "aisle", "shelf", "position"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (
            "Localização",
            {
                "fields": ("warehouse", "aisle", "shelf", "position"),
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
