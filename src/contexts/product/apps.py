from django.apps import AppConfig


class ProductConfig(AppConfig):
    """Configuração do Bounded Context: Product."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "contexts.product"
