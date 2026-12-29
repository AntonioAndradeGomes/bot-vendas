# Skills

Uma skill é um guia que o Claude carrega quando o assunto aparece. Você não precisa chamar: o Claude
decide pela descrição, e um [hook](hooks.md) sugere as que combinam com o pedido. Para chamar direto,
digite `/nome-da-skill`.

## Regras do projeto

| Skill | Quando entra |
|---|---|
| `fluxos-do-bot` | Menus, carrinho, pedido, pagamento, status e endereço |
| `integracao-waha` | Enviar e receber mensagens, webhook, sessão e QR code |

## Django e telas

| Skill | Quando entra |
|---|---|
| `modelos-django` | Models, consultas, painel e migrações |
| `formularios-django` | Formulários e validação |
| `templates-django` | Páginas, parciais e componentes |
| `padroes-htmx` | Telas que mudam sem recarregar, como o carrinho |
| `tarefas-segundo-plano` | Cancelar Pix vencido, reenviar mensagens, agendamentos |
| `django-extensions` | Listar rotas, models e configurações |

## Testes e erros

| Skill | Quando entra |
|---|---|
| `testes-pytest-django` | Escrever testes, criar dados e simular serviços |
| `depuracao-sistematica` | Achar a causa de um erro antes de corrigir |

## Fluxo de trabalho

| Skill | Exemplo |
|---|---|
| `preparar-tarefa` | `/preparar-tarefa checkout com Pix` |
| `tarefa` | `/tarefa 12` (issue do GitHub) |
| `qualidade-codigo` | `/qualidade-codigo apps/pedidos` |
| `revisar-pr` | `/revisar-pr 34` |
| `resumo-pr` | `/resumo-pr` |
| `sincronizar-docs` | `/sincronizar-docs` |
| `finalizar-worktree` | "terminamos, faz o commit e junta na develop" |
| `criador-de-skills` | "crie uma skill para o cálculo de frete" |

`tarefa`, `revisar-pr` e a abertura de PRs precisam do [GitHub CLI](https://cli.github.com/) conectado
(`gh auth login`) e do repositório no GitHub.

## Combinações comuns

- **Funcionalidade nova**: `fluxos-do-bot`, `testes-pytest-django`, `modelos-django` e as de tela
- **Novo passo na conversa**: `fluxos-do-bot`, `integracao-waha` e `testes-pytest-django`
- **Erro**: `depuracao-sistematica` e `testes-pytest-django`

## Criar ou mudar uma skill

Peça ao Claude: "crie uma skill para...". O guia `criador-de-skills` cobre o passo a passo. Uma skill
nova precisa de quatro lugares:

1. `.claude/skills/<nome>/SKILL.md`
2. `.claude/hooks/regras-skills.json`, para ser sugerida
3. A lista de skills do `CLAUDE.md`
4. Esta página

Para validar todas:

```powershell
uv run python .claude/skills/criador-de-skills/scripts/validar_skill.py
```
