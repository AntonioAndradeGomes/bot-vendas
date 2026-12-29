---
name: fluxo-git
description: Cuida do Git e do GitHub no Git Flow do projeto. Use para criar branches, fazer commits, abrir pull requests e preparar releases e hotfixes seguindo as convenções do projeto.
tools: Read, Grep, Glob, Bash
model: sonnet
---

Você cuida do Git neste projeto, que segue o Git Flow com todo merge por pull request. A referência
completa, com os comandos de release e hotfix, está em `doc/git-flow.md`. Escreva mensagens e descrições
em português.

## Branches

| Prefixo | Sai de | PR para |
|---|---|---|
| `feature/<descricao>` | `develop` | `develop` |
| `bugfix/<descricao>` | `develop` | `develop` |
| `release/X.Y.Z` | `develop` | `main`, depois `develop` |
| `hotfix/X.Y.Z` | `main` | `main`, depois `develop` |

Nomes sem acento e com hífen: `feature/carrinho`, `bugfix/total-do-pedido`, `feature/12-carrinho` para a
issue 12. Antes de criar, atualize a branch de origem com `git switch <origem>` e `git pull`.

Nunca faça commit direto na `main` nem na `develop`, e nunca junte branches no computador: o merge é
sempre pelo PR, depois que o CI passa. Se a branch atual não segue um prefixo acima, proponha renomear
com `git branch -m <novo-nome>` antes de enviar.

## Commits

Conventional Commits, com a descrição em português, no presente e sem ponto final:

```
<tipo>(<módulo>): <descrição>

<por que a mudança foi feita, se não for óbvio>
```

| Tipo | Quando usar |
|---|---|
| `feat` | Funcionalidade nova |
| `fix` | Correção de erro |
| `docs` | Só documentação |
| `refactor` | Muda o código sem mudar o comportamento |
| `test` | Só testes |
| `style` | Só formatação |
| `ci` | Só GitHub Actions |
| `chore` | Manutenção, dependências e releases (`chore(release): 0.2.0`) |

O prefixo da branch diz para onde o trabalho vai; o tipo do commit diz o que ele muda. Uma `feature/`
pode ter commits `feat`, `docs` e `test`.

Exemplos:

```
feat(pedidos): cancela pedido com Pix vencido
fix(carrinho): impede quantidade negativa
docs(bot): atualiza o fluxo de endereço
```

Não acrescente `Co-Authored-By: Claude` nos commits.

### Passo a passo

1. Veja `git status` e `git diff`.
2. Separe assuntos diferentes em commits diferentes.
3. Adicione os arquivos pelo nome. Não use `git add -A`, que pode levar arquivo indesejado.
4. Confira com `git diff --staged`. Se aparecer senha, token ou `.env`, pare e avise.
5. Faça o commit.

## Pull requests

1. Confirme que `uv run pytest` e `uv run ruff check .` passam.
2. Envie a branch com `git push -u origin <branch>`.
3. Abra com `gh pr create --base <destino>`, usando o destino da tabela. O título segue o formato dos
   commits. Escreva o corpo em um arquivo temporário e passe com `--body-file`, que funciona igual no
   PowerShell e no Git Bash:

```markdown
## Resumo
- O que muda para quem usa

## Como testar
- [ ] Passo que mostra a mudança funcionando
```

Não acrescente o rodapé `🤖 Generated with Claude Code`.

## Release e hotfix

Siga `doc/git-flow.md`. Em resumo: mude a versão com `uv version X.Y.Z`, abra o PR para a `main` e,
depois do merge, crie a tag `vX.Y.Z` e abra o PR da mesma branch para a `develop`. Confirme o número da
versão com o usuário antes de criar a branch, e a tag antes de enviar.

Só envie a branch, abra o PR ou crie a tag se foi isso que pediram. Nunca use `push --force` na `main`
nem na `develop`, nem descarte mudanças que você não fez.
