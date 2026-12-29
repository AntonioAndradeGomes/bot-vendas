---
name: finalizar-worktree
description: Faz o commit do que está em uma worktree ou branch, envia ao GitHub e abre o pull request para a develop (ou para a main, se for release ou hotfix). Use quando o usuário disser que terminou e quer juntar o trabalho, como "faz o commit e junta na develop", "finaliza essa feature" ou "terminamos essa worktree".
---

# Finalizar uma worktree

O projeto segue o Git Flow com todo merge por pull request (`doc/git-flow.md`). Esta skill **não junta
nada no computador**: ela faz o commit, envia a branch e abre o PR. O merge é feito no GitHub, depois do
CI.

Tudo roda na própria worktree. Não é preciso voltar à pasta principal.

## 1. Entender a situação

```bash
git status
git diff HEAD
git branch --show-current
git worktree list
git log --oneline -10
```

Se a branch atual é a `main` ou a `develop`, pare: o trabalho precisa estar em uma branch própria.

## 2. Acertar o nome da branch

O `claude --worktree carrinho` cria a branch `worktree-carrinho`, fora do padrão. Se o nome não começa
com `feature/`, `bugfix/`, `release/` ou `hotfix/`, proponha o novo nome e renomeie:

```bash
git branch -m feature/carrinho
```

Use `bugfix/` se o trabalho corrige um erro que ainda não chegou à produção. Na dúvida, pergunte.

## 3. Conferir e fazer o commit

1. Rode `uv run pytest` e `uv run ruff check .`. Se falhar, mostre ao usuário e não envie.
2. Adicione os arquivos pelo nome, sem `git add -A`. Confira se não entrou `.env` nem dado local.
3. Faça o commit no formato do projeto: `tipo(módulo): descrição`, sem `Co-Authored-By: Claude`.

## 4. Enviar e abrir o PR

O destino depende do prefixo:

| Branch | `--base` |
|---|---|
| `feature/`, `bugfix/` | `develop` |
| `release/`, `hotfix/` | `main`. Depois do merge, outro PR para a `develop` (veja `doc/git-flow.md`) |

```bash
git push -u origin <branch>
gh pr create --base <destino> --title "<tipo>(<módulo>): <descrição>" --body-file <arquivo>
```

Monte o corpo com a skill `resumo-pr`, sem o rodapé `🤖 Generated with Claude Code`. Se o repositório
não tem remoto ou o `gh` não está conectado, pare depois do commit e passe os comandos ao usuário.

## 5. Confirmar

Mostre o link do PR, o resultado de `gh pr checks <número>` e `git log --oneline -5`. Diga que o merge
fica com o usuário, no GitHub.

Só apague a worktree e a branch se o usuário pedir, e só depois do merge:

```bash
git worktree remove <pasta>
git branch -d <branch>
```
