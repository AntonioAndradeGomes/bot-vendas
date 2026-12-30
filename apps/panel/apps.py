from django.apps import AppConfig


class PanelConfig(AppConfig):
    """O que vale para o painel inteiro: textos de ajuda e filtros. Não tem tabelas."""

    name = "apps.panel"
    verbose_name = "Painel"
