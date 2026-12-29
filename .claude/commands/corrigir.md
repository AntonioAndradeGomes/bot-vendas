---
description: Corrige lint, formatação e tipos nos arquivos alterados
allowed-tools: Read, Edit, Bash(git status *), Bash(git diff *), Bash(uv run ruff *), Bash(uv run pyright *)
---

Corrija os problemas de lint, formatação e tipos dos arquivos Python alterados. $ARGUMENTS

1. Liste os arquivos com `git status --short` e `git diff --name-only develop...HEAD`. Em `release/` e
   `hotfix/`, compare com a `main`.
2. Rode `uv run ruff check --fix`, `uv run ruff format` e `uv run pyright` neles.
3. Corrija o que sobrou na causa. Não silencie com `# noqa` nem `# type: ignore`. Se não houver outro
   jeito, use o código específico e explique o motivo no comentário.
4. Rode as verificações de novo e diga o que corrigiu e o que ficou pendente.

Não mude o comportamento do código. Se um aviso revelar um erro de lógica, relate em vez de corrigir.
