---
name: finalizar-worktree
description: Faz o commit do que está em uma worktree ou branch e junta na main. Use quando o usuário disser que terminou e quer juntar o trabalho, como "faz o commit e junta na main" ou "terminamos essa worktree".
---

# Finalizar uma worktree

Junta o trabalho na `main` local. Se o usuário quer revisão antes, abra um PR em vez de juntar.

## 1. Entender a situação

```bash
git status
git diff HEAD
git branch --show-current
git worktree list
git log --oneline -10
```

A primeira linha de `git worktree list` é a pasta principal. Se a branch atual já é a `main`, pare: não
há o que juntar.

## 2. Conferir e fazer o commit

1. Rode `uv run pytest` e `uv run ruff check .`. Se falhar, mostre ao usuário e não junte.
2. Adicione os arquivos pelo nome, sem `git add -A`. Confira se não entrou `.env` nem dado local.
3. Faça o commit no formato do projeto: `tipo(módulo): descrição`.

## 3. Juntar na main

O merge roda na pasta principal. Se esta conversa começou em uma worktree, o Claude Code bloqueia
comandos do Git naquela pasta. Faça assim:

- **Se você entrou na worktree durante a conversa**, saia com a ferramenta `ExitWorktree`, mantendo a
  worktree.
- **Se a conversa começou nela** (`claude --worktree`), passe os comandos para o usuário rodar na pasta
  principal.

Na pasta principal, confirme que a branch é a `main` e que não há mudanças pendentes. Se houver, pare e
avise: não descarte nem guarde nada do usuário. Depois:

```bash
git merge --ff-only <branch>
```

Se o histórico divergiu, use `git merge <branch> --no-edit`. Em caso de conflito, mostre os arquivos e
pergunte antes de decidir algo que não seja evidente.

## 4. Confirmar

Rode os testes na `main` e mostre `git log --oneline -5`. Diga o que entrou, se foi avanço direto ou
commit de merge, e que nada foi enviado ao GitHub.

Só apague a worktree e a branch se o usuário pedir:

```bash
git worktree remove <pasta>
git branch -d <branch>
```
