"""PreToolUse: impede editar arquivos do projeto direto na branch principal.

Libera quando o arquivo está fora do repositório, é ignorado pelo Git ou ainda não há commits.
"""

import os
from pathlib import Path

from comum import arquivo_editado, git, ler_entrada, pasta_existente, responder

BRANCHES_PROTEGIDAS = {"main", "master"}
PASTA_DO_GIT = ("rev-parse", "--path-format=absolute", "--git-common-dir")


def deve_bloquear(arquivo: Path, projeto: Path) -> bool:
    pasta = pasta_existente(arquivo)
    repositorio = git(pasta, *PASTA_DO_GIT)
    if repositorio is None or repositorio != git(projeto, *PASTA_DO_GIT):
        return False
    if git(pasta, "branch", "--show-current") not in BRANCHES_PROTEGIDAS:
        return False
    if git(pasta, "rev-parse", "--verify", "--quiet", "HEAD") is None:
        return False
    return git(pasta, "check-ignore", "--quiet", str(arquivo)) is None


def main() -> None:
    entrada = ler_entrada()
    arquivo = arquivo_editado(entrada)
    projeto = Path(os.environ.get("CLAUDE_PROJECT_DIR") or str(entrada.get("cwd", ".")))
    if arquivo is None or not deve_bloquear(arquivo, projeto):
        return
    responder(
        "PreToolUse",
        permissionDecision="deny",
        permissionDecisionReason=(
            "Edição bloqueada: esta é a branch principal. Crie uma branch antes, por exemplo "
            "`git switch -c feat/descricao-curta`, e repita a edição."
        ),
    )


if __name__ == "__main__":
    main()
