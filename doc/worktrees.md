# Worktrees

Uma worktree é uma segunda pasta do mesmo repositório, em outra branch. Serve para trabalhar em duas
tarefas ao mesmo tempo sem misturar arquivos. Precisa de pelo menos um commit.

## Usar

```powershell
claude --worktree carrinho
```

O Claude cria a pasta `.claude/worktrees/carrinho`, na branch `worktree-carrinho`, e trabalha lá. Sua
pasta principal não muda. Antes de abrir o pull request, a branch é renomeada para o padrão do
[Git Flow](git-flow.md), como `feature/carrinho`.

A pasta nova não traz o que o Git ignora:

- **`.env`**: é copiado sozinho, porque está no `.worktreeinclude`.
- **Dependências**: rode `uv sync` na worktree.
- **Banco**: o `db.sqlite3` não é copiado. Rode `uv run manage.py migrate` para criar outro.

Para ligar dois servidores juntos, use outra porta: `uv run manage.py runserver 8001`.

## Terminar

Diga "terminamos, faz o commit e junta na develop". A skill `finalizar-worktree` roda os testes,
renomeia a branch, faz o commit, envia ao GitHub e abre o pull request para a `develop`. Nada é juntado
no seu computador: o merge é feito no GitHub, depois do CI.

Ao sair, o Claude Code pergunta se você quer manter ou remover a worktree. **Remover apaga também o que
não foi enviado.** Mantenha a worktree até o merge do PR, para poder corrigir o que a revisão pedir.

```powershell
git worktree list                              # Ver todas
git worktree remove .claude/worktrees/carrinho # Apagar uma
```
