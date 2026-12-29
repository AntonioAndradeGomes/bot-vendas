"""Cria a pasta de uma skill nova. Uso: uv run python iniciar_skill.py nome-da-skill"""

import sys
from pathlib import Path

from validar_skill import PASTA_DAS_SKILLS, erro_no_nome

MODELO = """---
name: {nome}
description: PREENCHER o que a skill faz. Use quando PREENCHER as situações.
---

# {titulo}

PREENCHER a regra principal, um exemplo e as armadilhas.
"""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    nome = sys.argv[1]
    if erro := erro_no_nome(nome):
        print(f"Nome inválido: {erro}")
        return 1
    pasta: Path = PASTA_DAS_SKILLS / nome
    if pasta.exists():
        print(f"A skill {nome} já existe em {pasta}")
        return 1
    pasta.mkdir()
    titulo = nome.replace("-", " ").capitalize()
    (pasta / "SKILL.md").write_text(MODELO.format(nome=nome, titulo=titulo), encoding="utf-8")
    print(f"Criada em {pasta}. Preencha o SKILL.md e rode validar_skill.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
