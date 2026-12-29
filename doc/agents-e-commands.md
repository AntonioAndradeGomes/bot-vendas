# Agents e commands

## Agents

Um agent é um assistente com uma função só. Ele trabalha em um contexto separado e devolve o resultado
para a conversa principal.

| Agent | O que faz | Como chamar |
|---|---|---|
| `revisor-de-codigo` | Revisa as mudanças contra os padrões e as regras do bot. Só relata, não altera | "use o revisor-de-codigo nas mudanças" |
| `fluxo-git` | Cria branches, commits, PRs, releases e hotfixes no Git Flow do projeto | "use o fluxo-git para fazer o commit" |

O revisor usa o modelo Opus, mais caro e mais cuidadoso. O `fluxo-git` usa o Sonnet. Para mudar, edite a
linha `model` do arquivo (`opus`, `sonnet`, `haiku` ou `inherit`, que usa o modelo da conversa).

### Criar um agent

Crie `.claude/agents/<nome>.md`:

```markdown
---
name: nome-do-agent
description: O que faz e quando usar.
tools: Read, Grep, Glob
model: sonnet
---

Você é responsável por...
```

Dê só as ferramentas necessárias. Um agent que não precisa alterar arquivos não recebe `Edit` nem
`Write`.

**Skill ou agent?** Use skill para ensinar como fazer algo. Use agent para entregar um trabalho separado,
como uma revisão, que geraria muito texto na conversa principal.

## Commands

| Command | O que faz |
|---|---|
| `/corrigir` | Corrige lint, formato e tipos dos arquivos alterados |

O Claude Code juntou commands e skills: um arquivo em `.claude/commands/` continua funcionando, e toda
skill também pode ser chamada com `/nome`. Mantivemos o `/corrigir` para seguir a referência. Para
comandos novos, prefira criar uma skill.
