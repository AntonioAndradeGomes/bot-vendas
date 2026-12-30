"""PostToolUse: confere o arquivo que acabou de ser editado e conta ao Claude o que falhou.

- `.py`: formata e analisa com o Ruff, depois confere os tipos com o Pyright.
- `models.py`: também atualiza o diagrama do banco em `doc/diagramas/`.
- `test_*.py`: também roda os testes do arquivo.
- `pyproject.toml`: instala as dependências com `uv sync`.

Roda tudo em sequência, para a análise ver o arquivo já formatado. Nunca bloqueia a edição.
"""

import subprocess
import sys
from pathlib import Path

from comum import arquivo_editado, git, ler_entrada, pasta_existente, responder

LIMITE_DE_LINHAS = 30
SEM_TESTES = 5  # Código do pytest quando o arquivo ainda não tem testes


def executar(titulo: str, comando: list[str], raiz: Path, aceitos: tuple[int, ...] = (0,)) -> str:
    """Roda o comando e devolve um resumo do problema, ou texto vazio se deu certo."""
    try:
        resultado = subprocess.run(
            comando,
            cwd=raiz,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
    except FileNotFoundError:
        return f"{titulo}: comando não encontrado ({comando[0]})."
    except subprocess.TimeoutExpired:
        return f"{titulo}: passou de 120 segundos e foi interrompido."
    if resultado.returncode in aceitos:
        return ""
    linhas = (resultado.stdout + resultado.stderr).strip().splitlines()
    return "\n".join([f"{titulo}:", *linhas[-LIMITE_DE_LINHAS:]])


def conferir(arquivo: Path, raiz: Path) -> list[str]:
    if arquivo.name == "pyproject.toml":
        return [executar("Falha ao instalar as dependências (uv sync)", ["uv", "sync"], raiz)]
    if arquivo.suffix != ".py" or "migrations" in arquivo.parts:
        return []

    def modulo(titulo: str, *argumentos: str, aceitos: tuple[int, ...] = (0,)) -> str:
        return executar(titulo, [sys.executable, "-m", *argumentos], raiz, aceitos)

    alvo = str(arquivo)
    problemas = [
        modulo("Ruff não conseguiu formatar", "ruff", "format", alvo),
        modulo("Ruff encontrou problemas", "ruff", "check", "--output-format=concise", alvo),
        modulo("Pyright encontrou erros de tipo", "pyright", alvo),
    ]
    if arquivo.name.startswith("test_"):
        problemas.append(
            modulo("Testes falharam", "pytest", alvo, "-x", "-q", aceitos=(0, SEM_TESTES))
        )
    if arquivo.name == "models.py" or arquivo.parent.name == "models":
        # Com o model quebrado no meio de uma edição, o comando falha e o diagrama anterior fica
        problemas.append(
            executar(
                "Diagrama do banco não foi atualizado (gerar_diagramas)",
                [sys.executable, "manage.py", "gerar_diagramas"],
                raiz,
            )
        )
    return problemas


def main() -> None:
    arquivo = arquivo_editado(ler_entrada())
    if arquivo is None or not arquivo.is_file():
        return
    raiz = git(pasta_existente(arquivo), "rev-parse", "--show-toplevel")
    if raiz is None or not (Path(raiz) / "pyproject.toml").is_file():
        return
    problemas = [problema for problema in conferir(arquivo, Path(raiz)) if problema]
    if problemas:
        texto = f"Conferência automática de {arquivo.name}:\n\n" + "\n\n".join(problemas)
        responder("PostToolUse", additionalContext=texto)


if __name__ == "__main__":
    main()
