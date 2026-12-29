# Worktrees

Uma worktree é uma segunda pasta do mesmo repositório, em outra branch. Serve para trabalhar em duas
tarefas ao mesmo tempo sem misturar arquivos. Precisa de pelo menos um commit.

## Usar

```powershell
claude --worktree carrinho
```

O Claude cria a pasta `.claude/worktrees/carrinho`, na branch `worktree-carrinho`, e trabalha lá. Sua
pasta principal não muda.

A pasta nova não traz o que o Git ignora:

- **`.env`**: é copiado sozinho, porque está no `.worktreeinclude`.
- **Dependências**: rode `uv sync` na worktree.
- **Banco**: o `db.sqlite3` não é copiado. Rode `uv run manage.py migrate` para criar outro.

Para ligar dois servidores juntos, use outra porta: `uv run manage.py runserver 8001`.

## Terminar

Diga "terminamos, faz o commit e junta na main". A skill `finalizar-worktree` roda os testes, faz o
commit e junta. Se a conversa começou com `--worktree`, o Claude Code não deixa mexer na pasta principal,
e a skill passa os comandos para você rodar.

Ao sair, o Claude Code pergunta se você quer manter ou remover a worktree. **Remover apaga também o que
não foi juntado.**

```powershell
git worktree list                              # Ver todas
git worktree remove .claude/worktrees/carrinho # Apagar uma
```
