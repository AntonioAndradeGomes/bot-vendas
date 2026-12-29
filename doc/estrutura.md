# Estrutura

A configuração segue o repositório
[claude-code-django](https://github.com/waldencui/claude-code-django), escrita em português e adaptada
às regras do bot, ao Windows e à versão atual do Claude Code.

```
bot-vendas/
├── CLAUDE.md                      # Lido em toda conversa
├── README.md                      # Apresentação do projeto
├── .mcp.json                      # Serviços externos (vazio por enquanto)
├── .mcp.example.json              # Blocos prontos para copiar
├── .worktreeinclude               # Arquivos ignorados que vão para as worktrees
├── pyproject.toml                 # Dependências, Ruff, Pyright e pytest
├── .claude/
│   ├── settings.json              # Hooks, permissões e ambiente
│   ├── agents/                    # revisor-de-codigo, fluxo-git
│   ├── commands/                  # /corrigir
│   ├── hooks/                     # Scripts em Python e as regras de sugestão
│   └── skills/                    # 18 guias
├── .github/workflows/             # 4 automações, desligadas
└── doc/                           # Esta documentação
```

## Equivalência com a referência

| Referência | Aqui |
|---|---|
| `CLAUDE.md` | `CLAUDE.md`, com as regras do bot |
| `README.md` | `README.md` do projeto; o guia de uso foi para `doc/` |
| `.claude/settings.json` | `.claude/settings.json` |
| `.claude/settings.md` | `doc/hooks.md` e `doc/configuracoes.md` |
| `agents/code-reviewer.md` | `agents/revisor-de-codigo.md` |
| `agents/github-workflow.md` | `agents/fluxo-git.md` |
| `commands/fix.md` | `commands/corrigir.md` |
| `hooks/skill-eval.sh` e `skill-eval.js` | `hooks/sugerir_skills.py` |
| `hooks/skill-rules.json` e `.schema.json` | `hooks/regras-skills.json` e `.schema.json` |
| Hooks escritos dentro do `settings.json` | `hooks/proteger_main.py` e `hooks/conferir_edicao.py` |
| `skills/celery-patterns` | `skills/tarefas-segundo-plano` |
| `skills/code-quality` | `skills/qualidade-codigo` |
| `skills/django-extensions` | `skills/django-extensions` |
| `skills/django-forms` | `skills/formularios-django` |
| `skills/django-models` | `skills/modelos-django` |
| `skills/django-templates` | `skills/templates-django` |
| `skills/docs-sync` | `skills/sincronizar-docs` |
| `skills/htmx-patterns` | `skills/padroes-htmx` |
| `skills/onboard` | `skills/preparar-tarefa` |
| `skills/pr-review` | `skills/revisar-pr` |
| `skills/pr-summary` | `skills/resumo-pr` |
| `skills/pytest-django-patterns` | `skills/testes-pytest-django` |
| `skills/skill-creator` | `skills/criador-de-skills` |
| `skills/systematic-debugging` | `skills/depuracao-sistematica` |
| `skills/ticket` | `skills/tarefa` |
| `skills/worktree-commit-merge` | `skills/finalizar-worktree` |
| Não existe | `skills/fluxos-do-bot` e `skills/integracao-waha` |
| `.mcp.json` | `.mcp.json` vazio e `.mcp.example.json` |
| `.envrc` | `.worktreeinclude` |
| `workflows/pr-claude-code-review.yml` | `workflows/pr-revisao-claude.yml` |
| `workflows/scheduled-claude-code-docs-sync.yml` | `workflows/agendado-docs.yml` |
| `workflows/scheduled-claude-code-quality.yml` | `workflows/agendado-qualidade.yml` |
| `workflows/scheduled-claude-code-dependency-audit.yml` | `workflows/agendado-dependencias.yml` |

## O que mudou e por quê

- **Hooks em Python.** Os originais usam comandos do Linux e Node, e leem a variável
  `CLAUDE_TOOL_INPUT_FILE_PATH`, que não consta na documentação atual do Claude Code. Os daqui leem os
  dados pelo formato documentado e funcionam no Windows só com o `uv`.
- **MCP vazio.** Dos pacotes do `.mcp.json` original, os cinco que consultamos (`@anthropic/mcp-jira`,
  `-github`, `-linear`, `-sentry` e `-slack`) não existem no npm. Deixamos exemplos com servidores
  atuais.
- **Issues do GitHub no lugar do Jira.** A skill `tarefa` usa o que você já terá.
- **Celery como opção.** A skill traz primeiro o padrão mais simples proposto para o MVP. O uso de Celery
  ainda não foi decidido.
- **Automações do GitHub desligadas.** Elas consomem créditos do Claude. As originais de qualidade e
  dependências também eram para TypeScript e npm; as daqui usam Python e uv.
- **`.worktreeinclude` no lugar do `.envrc`.** O `.envrc` depende do direnv, pouco prático no
  PowerShell. O Claude Code já copia o `.env` sozinho com esse arquivo.
- **Skill de worktree.** O Claude Code hoje bloqueia comandos do Git na pasta principal quando a conversa
  está isolada em uma worktree. A skill considera isso.
