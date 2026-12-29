# GitHub Actions

## CI

O `ci.yml` roda em cada pull request e em cada envio à `main` ou à `develop`. Ele confere o lint e o formato com o
Ruff, os tipos com o Pyright, o `manage.py check` e os testes. Não usa o Claude nem gasta créditos, por
isso já vem ligado. Enquanto o projeto não tiver testes, o passo do pytest só deixa um aviso.

## Automações com o Claude

Quatro automações usam o Claude dentro do GitHub. **Todas vêm desligadas**, porque consomem créditos.

| Arquivo | Quando roda | O que faz | Liga com |
|---|---|---|---|
| `pr-revisao-claude.yml` | A cada PR e a cada `@claude` em um PR | Revisa e responde | `CLAUDE_REVISAO_PR` |
| `agendado-docs.yml` | Dia 1º, 9h | Corrige documentação errada | `CLAUDE_ROTINAS` |
| `agendado-qualidade.yml` | Domingo, 8h | Revisa um módulo sorteado | `CLAUDE_ROTINAS` |
| `agendado-dependencias.yml` | Dias 1º e 15, 10h | Atualiza pacotes e procura falhas de segurança | `CLAUDE_ROTINAS` |

Os horários são de Brasília. As rotinas partem da `develop`, a branch padrão, e entregam o resultado em
um PR para ela, em branches `feature/` ou `bugfix/`. Nada entra sem você.

### Ativar

1. Envie o projeto para o GitHub.
2. Instale o [aplicativo do Claude](https://github.com/apps/claude) no repositório.
3. Em **Settings > Secrets and variables > Actions**, na aba **Secrets**, crie `ANTHROPIC_API_KEY` com
   uma chave do [Claude Console](https://platform.claude.com).
4. Na aba **Variables**, crie `CLAUDE_REVISAO_PR` com o valor `true`. Quando quiser as rotinas, crie
   também `CLAUDE_ROTINAS`.

Para desligar, apague a variável ou mude o valor.

A `SECRET_KEY` do Django não precisa de secret. As rotinas que rodam testes geram uma chave aleatória a
cada execução, oculta nos logs, porque o `settings.py` não inicia sem ela.

Se preferir usar a sua assinatura do Claude em vez da chave, gere um token com `claude setup-token`,
salve como `CLAUDE_CODE_OAUTH_TOKEN` e troque, nos arquivos, a linha `anthropic_api_key` por:

```yaml
claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
```

### Custos

Cada execução gasta créditos do Claude e minutos do GitHub. O repositório de referência estima de 10 a 50
dólares por mês com tudo ligado, mas o valor depende do modelo e da quantidade de PRs. Comece só pela
revisão de PRs, acompanhe o gasto no Console e defina um limite lá.

Para gastar menos, reduza o `--max-turns` ou troque o `--model` no arquivo.

### Situação

O projeto já está no GitHub, mas estas automações ainda não rodaram, porque seguem desligadas. Ao
ativar, teste primeiro com um PR pequeno. As rotinas podem ser disparadas à mão na aba **Actions**,
em **Run workflow**.
