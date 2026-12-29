"""Valida as skills do projeto. Uso: uv run python validar_skill.py [nome-da-skill]

Sem nome, valida todas. Usa só a biblioteca padrão, então confere cabeçalhos simples
(uma linha por campo), que é o formato adotado no projeto.
"""

import re
import sys
from pathlib import Path

PASTA_DAS_SKILLS = Path(__file__).resolve().parents[2]
LIMITE_DE_LINHAS = 500


def erro_no_nome(nome: str) -> str | None:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nome):
        return "use minúsculas, números e hífen, sem acento"
    if len(nome) > 64:
        return "use até 64 caracteres"
    return None


def erros_da_skill(pasta: Path) -> list[str]:
    arquivo = pasta / "SKILL.md"
    if not arquivo.is_file():
        return ["falta o arquivo SKILL.md"]
    texto = arquivo.read_text(encoding="utf-8")
    cabecalho = re.match(r"---\n(.*?)\n---\n", texto, re.DOTALL)
    if not cabecalho:
        return ["o arquivo precisa começar com o cabeçalho entre ---"]

    campos = dict(re.findall(r"^([\w-]+):[ \t]*(.*)$", cabecalho[1], re.MULTILINE))
    nome, descricao = campos.get("name", ""), campos.get("description", "").strip("\"'")
    erros = list[str]()
    if erro := erro_no_nome(nome):
        erros.append(f"name: {erro}")
    if nome != pasta.name:
        erros.append(f"name ({nome}) é diferente do nome da pasta")
    if not descricao or len(descricao) > 1024 or re.search("[<>]", descricao):
        erros.append("description: preencha com até 1024 caracteres, sem < nem >")
    if ": " in descricao and campos["description"][0] not in "\"'":
        erros.append('description: tem ": ", então coloque o texto entre aspas')
    if "PREENCHER" in texto:
        erros.append("ainda há trechos PREENCHER")
    if len(texto.splitlines()) > LIMITE_DE_LINHAS:
        erros.append(f"passou de {LIMITE_DE_LINHAS} linhas; mova detalhes para references/")
    links = re.findall(
        r"\]\((?!https?:|#)([^)#]+)", re.sub(r"```.*?```", "", texto, flags=re.DOTALL)
    )
    erros += [f"link quebrado: {link}" for link in links if not (pasta / link).exists()]
    return erros


def main() -> int:
    if len(sys.argv) > 1:
        pastas = [PASTA_DAS_SKILLS / sys.argv[1]]
    else:
        pastas = sorted(item for item in PASTA_DAS_SKILLS.iterdir() if item.is_dir())
    com_erro = 0
    for pasta in pastas:
        erros = erros_da_skill(pasta)
        com_erro += bool(erros)
        print(f"{'ERRO' if erros else 'ok  '} {pasta.name}")
        for erro in erros:
            print(f"     - {erro}")
    return 1 if com_erro else 0


if __name__ == "__main__":
    sys.exit(main())
