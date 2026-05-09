from django.apps import AppConfig


class LocationConfig(AppConfig):
    """Configuração do Bounded Context: Location."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "contexts.location"
