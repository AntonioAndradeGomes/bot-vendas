# Bot de vendas no WhatsApp

Bot de WhatsApp com catálogo web para uma loja de produtos de limpeza. O cliente faz o pedido pela
conversa, escolhe os produtos no site, paga e recebe os avisos de status no próprio WhatsApp.

> **Situação:** MVP no início. Os fluxos estão validados, e o painel já cadastra produtos,
> categorias e marcas. O bot, as páginas do catálogo e os pedidos ainda não existem.

## Tecnologias

| Parte | Escolha | Situação |
|---|---|---|
| Linguagem | Python 3.13 com [uv](https://docs.astral.sh/uv/) | Em uso |
| Site e painel | Django 6.1, com [Jazzmin](https://django-jazzmin.readthedocs.io/) no painel | Em uso |
| Banco | SQLite no início, Postgres depois | SQLite em uso |
| Carrinho dinâmico | HTMX | A instalar |
| WhatsApp | [WAHA](https://waha.devlike.pro/), em Docker | A configurar |
| Pagamento | Mercado Pago ou Asaas | A decidir |

## Como rodar

Você precisa do [uv](https://docs.astral.sh/uv/getting-started/installation/) e do Git. No PowerShell:

```powershell
uv sync
uv run manage.py migrate
uv run manage.py createsuperuser
uv run manage.py runserver
```

O painel abre em http://localhost:8000/admin.

## Como conferir o código

```powershell
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

## Estrutura

```
bot-vendas/
├── CLAUDE.md          # O que o Claude lê ao abrir o projeto
├── config/            # Configurações e rotas do Django
├── apps/              # Módulos do sistema
├── templates/         # Páginas
├── tests/             # Testes
├── doc/               # Documentação
├── .claude/           # Skills, agents, commands e hooks do Claude Code
└── .github/workflows/ # Automações do GitHub, desligadas até você ativar
```

## Documentação

Comece pelo [índice da documentação](doc/README.md). Os atalhos mais usados:

- [Primeiros passos](doc/primeiros-passos.md)
- [Git Flow](doc/git-flow.md)
- [Regras e fluxos do bot](doc/bot/README.md)
- [Como o Claude está configurado](doc/estrutura.md)

## Créditos

A configuração do Claude Code foi adaptada de
[waldencui/claude-code-django](https://github.com/waldencui/claude-code-django) (licença MIT). Veja os
[créditos](doc/creditos.md).
