# Git Flow

O projeto segue o Git Flow, com uma diferença: **todo merge passa por pull request**, para o CI conferir
antes. Não use o `git flow ... finish`, que junta as branches no seu computador.

## Branches

| Branch | Sai de | Volta para | Para quê |
|---|---|---|---|
| `main` | — | — | O que está em produção. Cada versão tem uma tag `vX.Y.Z` |
| `develop` | `main` | — | Integração do que vai para a próxima versão. É a branch padrão no GitHub |
| `feature/<descricao>` | `develop` | `develop` | Funcionalidade, documentação, manutenção, CI |
| `bugfix/<descricao>` | `develop` | `develop` | Erro que ainda não chegou à produção |
| `release/X.Y.Z` | `develop` | `main` e `develop` | Prepara uma versão: número, ajustes finais |
| `hotfix/X.Y.Z` | `main` | `main` e `develop` | Erro urgente em produção |

Nomes sem acento e com hífen: `feature/carrinho`, `bugfix/total-do-pedido`, `release/0.2.0`,
`hotfix/0.2.1`. Em uma issue, ponha o número na frente: `feature/12-carrinho`.

Ninguém edita direto na `main` nem na `develop`. O hook `proteger_main.py` bloqueia o Claude, e o CI
roda em todo PR.

## Commits

Os commits continuam em Conventional Commits, com a descrição em português: `feat(pedidos): cancela Pix
vencido`. O prefixo da branch diz para onde o trabalho vai; o tipo do commit diz o que ele muda. Uma
`feature/` pode ter commits `feat`, `docs`, `test` e `chore`.

## Feature e bugfix

```powershell
git switch develop
git pull
git switch -c feature/carrinho

# ... commits ...

git push -u origin feature/carrinho
gh pr create --base develop
```

No GitHub, junte com **Create a merge commit** e apague a branch. Depois, no seu computador:

```powershell
git switch develop
git pull
git branch -d feature/carrinho
```

## Release

As versões seguem o [SemVer](https://semver.org/lang/pt-BR/): `0.2.0` para funcionalidades novas,
`0.2.1` para correções. O número fica em `version`, no `pyproject.toml`.

```powershell
git switch develop
git pull
git switch -c release/0.2.0
uv version 0.2.0
git add pyproject.toml uv.lock
git commit -m "chore(release): 0.2.0"
git push -u origin release/0.2.0
gh pr create --base main --title "chore(release): 0.2.0"
```

Na `release/`, só entram ajustes da própria versão: número, textos, correções pequenas. Funcionalidade
nova espera a próxima.

Depois do merge na `main`, crie a tag e leve a versão de volta para a `develop`:

```powershell
git switch main
git pull
git tag -a v0.2.0 -m "0.2.0"
git push origin v0.2.0
gh pr create --base develop --head release/0.2.0 --title "chore(release): 0.2.0 na develop"
```

Só apague a `release/` depois que os dois PRs entrarem.

## Hotfix

Igual à release, mas sai da `main` e sobe só o último número:

```powershell
git switch main
git pull
git switch -c hotfix/0.2.1
uv version 0.2.1

# ... correção e teste ...

git push -u origin hotfix/0.2.1
gh pr create --base main
```

Depois do merge, crie a tag `v0.2.1` e abra o PR da `hotfix/0.2.1` para a `develop`, como na release. Se
houver uma `release/` aberta, abra o PR para ela em vez da `develop`.

## Conflitos

Se o PR para a `develop` tiver conflito, resolva na sua branch, nunca na `develop`:

```powershell
git switch feature/carrinho
git merge develop
# resolva, rode os testes, faça o commit
git push
```

Nunca use `push --force` na `main` nem na `develop`.
