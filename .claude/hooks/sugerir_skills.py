"""UserPromptSubmit: lê o pedido do usuário e sugere ao Claude as skills que combinam com ele.

As regras ficam em `regras-skills.json`. Maiúsculas e acentos não fazem diferença.
"""

import json
import re
import unicodedata
from pathlib import Path
from typing import TypedDict

from comum import ler_entrada, responder

REGRAS = Path(__file__).with_name("regras-skills.json")
CAMINHO = re.compile(r"[\w.\-]+(?:/[\w.\-]+)+/?|[\w\-]+\.(?:py|html|css|js|json|toml|md|ya?ml)\b")


class Skill(TypedDict, total=False):
    prioridade: int
    palavras: list[str]
    intencoes: list[str]
    caminhos: list[str]
    codigo: list[str]
    excluir: list[str]
    relacionadas: list[str]


class Configuracao(TypedDict):
    pontuacaoMinima: int
    maximoDeSkills: int


class Regras(TypedDict):
    configuracao: Configuracao
    pontos: dict[str, int]
    pastas: dict[str, str]
    skills: dict[str, Skill]


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    return "".join(letra for letra in sem_acento if unicodedata.category(letra) != "Mn")


def contem_palavra(texto: str, palavra: str) -> bool:
    """Procura a palavra inteira. Um asterisco no fim aceita qualquer terminação (`test*`)."""
    fim = r"\w*" if palavra.endswith("*") else r"(?!\w)"
    return bool(re.search(rf"(?<!\w){re.escape(normalizar(palavra.rstrip('*')))}{fim}", texto))


def pontuar(
    nome: str, skill: Skill, regras: Regras, pedido: str, texto: str, caminhos: list[Path]
) -> tuple[int, list[str]]:
    pontos, motivos = regras["pontos"], list[str]()
    if any(re.search(padrao, texto) for padrao in skill.get("excluir", [])):
        return 0, motivos

    total = 0
    for palavra in skill.get("palavras", []):
        if contem_palavra(texto, palavra):
            total += pontos["palavra"]
            motivos.append(f'"{palavra.rstrip("*")}"')
    if any(re.search(padrao, texto) for padrao in skill.get("intencoes", [])):
        total += pontos["intencao"]
        motivos.append("intenção do pedido")
    if any(trecho in pedido for trecho in skill.get("codigo", [])):
        total += pontos["codigo"]
        motivos.append("trecho de código")
    for caminho in caminhos:
        if any(caminho.full_match(padrao) for padrao in skill.get("caminhos", [])):
            total += pontos["caminho"]
            motivos.append(f"arquivo {caminho.as_posix()}")
        elif any(
            alvo == nome and caminho.is_relative_to(pasta)
            for pasta, alvo in regras["pastas"].items()
        ):
            total += pontos["pasta"]
            motivos.append(f"pasta de {caminho.as_posix()}")
    return total, motivos


def sugerir(pedido: str, regras: Regras) -> str:
    texto = normalizar(pedido)
    caminhos = [Path(item) for item in CAMINHO.findall(pedido.replace("\\", "/"))]
    skills = regras["skills"]
    achadas = [
        (*pontuar(nome, skill, regras, pedido, texto, caminhos), nome)
        for nome, skill in skills.items()
    ]
    achadas = [item for item in achadas if item[0] >= regras["configuracao"]["pontuacaoMinima"]]
    achadas.sort(key=lambda item: (item[0], skills[item[2]].get("prioridade", 5)), reverse=True)
    achadas = achadas[: regras["configuracao"]["maximoDeSkills"]]
    if not achadas:
        return ""

    nomes = [nome for _, _, nome in achadas]
    linhas = ["Skills do projeto que parecem combinar com este pedido:"]
    linhas += [f"- {nome} (por causa de: {', '.join(motivos[:3])})" for _, motivos, nome in achadas]
    ligadas = dict.fromkeys(r for nome in nomes for r in skills[nome].get("relacionadas", []))
    if outras := [nome for nome in ligadas if nome not in nomes]:
        linhas.append(f"Relacionadas: {', '.join(outras)}.")
    linhas.append(
        "Avalie cada uma e carregue com a ferramenta Skill as que servirem, antes de implementar."
    )
    return "\n".join(linhas)


def main() -> None:
    pedido = str(ler_entrada().get("prompt") or "")
    if sugestao := sugerir(pedido, json.loads(REGRAS.read_text(encoding="utf-8"))):
        responder("UserPromptSubmit", additionalContext=sugestao)


if __name__ == "__main__":
    main()
