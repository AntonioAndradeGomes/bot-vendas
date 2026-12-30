from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandParser

from tools.diagrams.excalidraw import render
from tools.diagrams.schema import all_diagrams

DEFAULT_OUTPUT = Path("doc", "diagramas", "banco-de-dados.excalidraw")


class Command(BaseCommand):
    help = "Desenha os models em um arquivo do Excalidraw: classes, ER e tabelas do banco."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--output",
            type=Path,
            default=settings.BASE_DIR / DEFAULT_OUTPUT,
            help=f"Arquivo de saída. Padrão: {DEFAULT_OUTPUT.as_posix()}",
        )

    def handle(self, *args: object, output: Path, **options: object) -> None:
        # Monta tudo antes de gravar: se um model estiver quebrado, o arquivo anterior fica intacto
        content = render(all_diagrams())
        if output.is_file() and output.read_text(encoding="utf-8") == content:
            self.stdout.write(f"{output.name} já estava atualizado.")
            return
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_suffix(".tmp")
        temporary.write_text(content, encoding="utf-8", newline="\n")
        temporary.replace(output)
        self.stdout.write(self.style.SUCCESS(f"{output.name} atualizado."))
