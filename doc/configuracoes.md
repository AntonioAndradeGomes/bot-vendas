# Configurações

## CLAUDE.md

O Claude lê este arquivo no começo de toda conversa. Coloque ali só o que vale sempre: tecnologias,
comandos, regras críticas e convenções. O que só importa em um assunto vai para uma skill. Quanto maior o
arquivo, menos atenção cada regra recebe.

Preferências só suas vão em `CLAUDE.local.md`, que não entra no Git.

## .claude/settings.json

### Ambiente (`env`)

| Variável | Valor | Para que serve |
|---|---|---|
| `INSIDE_CLAUDE_CODE` | `1` | Um script pode saber que foi chamado pelo Claude |
| `PYTHONUTF8` | `1` | Acentos corretos no Windows |
| `BASH_DEFAULT_TIMEOUT_MS` | `420000` | Tempo padrão de um comando: 7 minutos |
| `BASH_MAX_TIMEOUT_MS` | `420000` | Tempo máximo de um comando: 7 minutos |

### Permissões (`permissions`)

- **Liberado sem perguntar**: testes, Ruff, Pyright e consultas do Git (`status`, `diff`, `log`).
- **Proibido**: ler `.env`, `.env.local` e `.env.producao`.
- Todo o resto segue o modo de permissão que você usa.

A proibição vale para a leitura de arquivos pelo Claude. Ela não torna o `.env` secreto: um programa do
projeto continua podendo ler. Em desenvolvimento, use só chaves de teste.

### Atribuição (`attribution`)

Os campos `commit` e `pr` vazios fazem o Claude Code não acrescentar a linha `Co-Authored-By: Claude`
nos commits nem o rodapé `🤖 Generated with Claude Code` nos pull requests. O `CLAUDE.md` repete a
regra, para valer também no agent `fluxo-git` e no GitHub Actions.

### Hooks

Veja [Hooks](hooks.md).

### Suas preferências

Crie `.claude/settings.local.json` para mudar algo só na sua máquina. Ele vale mais que o
`settings.json` e não entra no Git. Exemplo, com outro modelo:

```json
{ "model": "opus" }
```

## pyproject.toml

| Seção | O que define |
|---|---|
| `[tool.ruff]` | Linhas de até 100 colunas, migrações ignoradas |
| `[tool.ruff.lint]` | Erros comuns, imports, Python moderno, boas práticas do Django e tipos obrigatórios |
| `[tool.pyright]` | Confere `apps`, `config` e `tests` no modo `standard` |
| `[tool.pytest.ini_options]` | Usa `config.settings` e procura testes em `tests/` |

A referência usa o Pyright no modo `strict`. Começamos em `standard`, porque o Django gera muitos avisos
no modo rígido. Para mudar, troque `typeCheckingMode`.

## Análise de código em tempo real (opcional)

O Claude Code tem um plugin que mostra os erros de tipo enquanto ele edita. Procure `pyright-lsp` em
`/plugin`. O hook de conferência já cobre o essencial sem ele.
