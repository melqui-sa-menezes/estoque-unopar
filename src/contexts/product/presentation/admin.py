"""
Configuração do Django Admin para Category e Product.
"""

from django.contrib import admin

from contexts.product.models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin para gerenciar categorias."""

    list_display = ["name", "description", "created_at"]
    search_fields = ["name"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (
            "Informações básicas",
            {
                "fields": ("name", "description"),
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


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin para gerenciar produtos."""

    list_display = [
        "name",
        "category",
        "quantity_on_hand",
        "unit_price",
        "stock_location",
    ]
    list_filter = ["category", "stock_location__warehouse"]
    search_fields = ["name", "description"]
    raw_id_fields = ["category", "stock_location"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (
            "Identificação",
            {
                "fields": ("name", "description", "category"),
            },
        ),
        (
            "Estoque",
            {
                "fields": ("quantity_on_hand", "unit_price", "stock_location"),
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
