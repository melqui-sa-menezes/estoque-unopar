from django.apps import AppConfig


class StockConfig(AppConfig):
    """Configuração do Bounded Context: Stock."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "contexts.stock"
