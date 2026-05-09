from django.apps import AppConfig


class ReportConfig(AppConfig):
    """Configuração do Bounded Context: Report."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "contexts.report"
