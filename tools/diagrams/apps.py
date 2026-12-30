from django.apps import AppConfig


class DiagramsConfig(AppConfig):
    """Ferramenta de desenvolvimento: desenha os models em doc/diagramas. Não tem tabelas."""

    name = "tools.diagrams"
    verbose_name = "Diagramas"
