"""Funções usadas por todos os hooks. Só a biblioteca padrão, para funcionar em qualquer sistema."""

import json
import subprocess
import sys
from pathlib import Path


def ler_entrada() -> dict[str, object]:
    """Lê o JSON que o Claude Code envia. O Windows não usa UTF-8 por padrão, então força aqui."""
    dados = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
    return dados if isinstance(dados, dict) else {}


def responder(evento: str, **campos: str) -> None:
    """Devolve a resposta no formato que o Claude Code espera."""
    resposta = {"hookSpecificOutput": {"hookEventName": evento, **campos}}
    sys.stdout.buffer.write(json.dumps(resposta, ensure_ascii=False).encode("utf-8"))


def arquivo_editado(entrada: dict[str, object]) -> Path | None:
    """Caminho absoluto do arquivo que a ferramenta Edit ou Write vai alterar ou alterou."""
    ferramenta = entrada.get("tool_input")
    if not isinstance(ferramenta, dict) or not ferramenta.get("file_path"):
        return None
    caminho = Path(str(ferramenta["file_path"]))
    return caminho if caminho.is_absolute() else Path(str(entrada.get("cwd", "."))) / caminho


def pasta_existente(caminho: Path) -> Path:
    """Primeira pasta acima do arquivo que já existe (o arquivo pode ser novo)."""
    return next(pasta for pasta in caminho.parents if pasta.is_dir())


def git(pasta: Path, *argumentos: str) -> str | None:
    """Saída de um comando git, ou None se ele falhar."""
    resultado = subprocess.run(
        ["git", "-C", str(pasta), *argumentos],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return resultado.stdout.strip() if resultado.returncode == 0 else None
