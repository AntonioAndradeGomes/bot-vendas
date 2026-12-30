from django.apps import AppConfig


class HistoryConfig(AppConfig):
    """Página do histórico no painel. Usa a tabela que o Django já grava, sem criar outra."""

    name = "apps.history"
    verbose_name = "Histórico"
