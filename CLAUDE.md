# Bot de vendas no WhatsApp

Bot de WhatsApp com catálogo web para uma loja de produtos de limpeza. O cliente conversa por menus
numerados, escolhe os produtos no site e acompanha o pedido pela conversa. É um MVP.

Responda, comente e documente em português do Brasil.

## Resumo técnico

- **Linguagem**: Python 3.13, com `uv`
- **Framework**: Django 6.1, com o painel administrativo para produtos e pedidos
- **Painel**: Jazzmin, com ícones, cores e textos descritos em `doc/painel.md`
- **Banco**: SQLite agora; Postgres antes de ir para produção
- **Catálogo**: templates do Django com HTMX (HTMX ainda não instalado)
- **WhatsApp**: WAHA em Docker, com menus numerados (ainda não configurado)
- **Testes**: `uv run pytest`
- **Lint e formato**: `uv run ruff check .` e `uv run ruff format .`
- **Tipos**: `uv run pyright`

## Pastas

- `config/`: configurações e rotas principais
- `apps/`: um módulo Django por assunto (ex.: `apps/pedidos/`)
- `templates/`: páginas; parciais do HTMX começam com `_`
- `static/`: CSS, JavaScript e imagens do projeto; os do painel ficam em `static/painel/`
- `locale/`: traduções do que o Django e o Jazzmin deixam em inglês
- `tools/`: ferramentas de desenvolvimento, fora da loja, como o gerador do diagrama do banco
- `tests/`: testes, espelhando `apps/` e `tools/`
- `doc/`: documentação. As regras do negócio ficam em `doc/bot/`
- `.claude/`: skills, agents, commands e hooks

## Regras do bot

Antes de mexer em produto, conversa, carrinho, pedido, pagamento ou endereço, leia o arquivo do fluxo em
`doc/bot/`. As regras de lá foram validadas com o dono do projeto: não mude nem complete uma regra
por conta própria. Se faltar uma definição, pergunte.

As que mais causam erro:

- O bot só responde a quem escreveu e só inicia mensagem para avisos de um pedido existente. Nunca
  faça disparo em massa: o WAHA não é oficial e o número pode ser bloqueado.
- O envio de mensagens passa por uma camada própria. Nenhuma regra de negócio chama o WAHA direto.
- O pedido nasce em "Confirmar pedido", como `aguardando_pagamento`.
- Pix não pago em 30 minutos cancela o pedido e mantém o carrinho.
- Produto tem nenhuma, uma ou várias categorias, e no máximo uma marca, opcional. Apagar categoria ou
  marca só apaga produtos se a pessoa escolher.
- Frete, área de entrega e editar ou excluir endereço estão fora do MVP.

## Estilo de código

- Código em inglês: apps, models, campos, funções, variáveis e nomes de testes (`apps/products`,
  `Product`, `cart_is_empty`). Fica em português o que a pessoa lê: `verbose_name` e `help_text` do
  painel, mensagens, textos para o cliente, comentários e documentação.
- Tipos obrigatórios em funções. Evite `Any`; prefira o tipo certo ou `object`.
- Retorne cedo em vez de aninhar condicionais. Prefira composição a herança.
- Dinheiro é sempre `Decimal`, nunca `float`.
- Textos para o cliente em português, no tom das mensagens de `doc/bot/`.

## Regras críticas

### Erros
- Nunca engula um erro em silêncio. Registre no log com contexto (número do pedido, operação).
- Não grave telefone, endereço nem conteúdo de conversa no log.
- Sempre dê um retorno ao usuário: mensagem do Django no site, texto do bot na conversa.

### Views
- Prefira views em função e restrinja o método com `require_GET`, `require_POST` ou equivalente.
- Devolva o código HTTP correto. Use `select_related()` e `prefetch_related()` para evitar N+1.
- Regra de negócio fica no model ou no queryset, não na view.

### Templates e HTMX
- Páginas estendem `base.html`; respostas do HTMX usam parciais (`_carrinho.html`).
- Todo pedido HTMX tem indicador de carregamento e desabilita o botão durante o envio.

### Webhooks e tarefas
- Confira a assinatura antes de confiar no corpo da requisição.
- Tudo que recebe webhook ou roda em segundo plano precisa ser idempotente.

### Segredos
- Senhas, tokens e a `SECRET_KEY` ficam no `.env`, que não vai para o Git.

## Testes

- Escreva primeiro o teste que falha, depois o código (TDD).
- Teste o comportamento, não a implementação. Use Factory Boy para criar dados.
- Simule WAHA, gateway de pagamento e consulta de CEP: nenhum teste acessa a rede.

## Git

Git Flow, com todo merge por pull request. Detalhes e comandos em `doc/git-flow.md`.

- **`main`**: produção, com tag `vX.Y.Z` a cada versão. **`develop`**: integração e branch padrão.
- **Branches**: `feature/` e `bugfix/` saem da `develop` e voltam para ela; `release/X.Y.Z` sai da
  `develop`, e `hotfix/X.Y.Z` sai da `main`. As duas últimas voltam para a `main` e para a `develop`.
  Nomes sem acento: `feature/carrinho`, `bugfix/total-do-pedido`.
- **Pull request**: `--base develop`, exceto `release/` e `hotfix/`, que vão para a `main`. Nunca faça
  merge no computador nem `push --force` na `main` ou na `develop`.
- **Commit**: Conventional Commits, com a descrição em português (`feat(pedidos): cancela Pix vencido`)
- Não edite direto na `main` nem na `develop`: um hook bloqueia. Crie a branch antes.
- **Sem atribuição ao Claude**: nenhum commit leva a linha `Co-Authored-By: Claude`, e nenhum pull
  request leva o rodapé `🤖 Generated with Claude Code`. Vale também para quem usa o agent
  `fluxo-git`, as skills e as automações do GitHub Actions.

## Skills

Veja se alguma skill se aplica antes de começar:

- Conversa, menus e regras do negócio → `fluxos-do-bot`
- Enviar ou receber mensagens → `integracao-waha`
- Models, consultas e migrações → `modelos-django`
- Formulários → `formularios-django`
- Páginas → `templates-django` e `padroes-htmx`
- Tarefas agendadas ou em segundo plano → `tarefas-segundo-plano`
- Testes → `testes-pytest-django`
- Erros e falhas → `depuracao-sistematica`
- Explorar o projeto → `django-extensions`
- Começar uma tarefa → `preparar-tarefa`; resolver uma issue → `tarefa`
- Revisão e entrega → `qualidade-codigo`, `revisar-pr`, `resumo-pr`, `finalizar-worktree`
- Documentação → `sincronizar-docs`; skill nova → `criador-de-skills`

## Comandos

```powershell
uv sync                              # Instala as dependências
uv run manage.py runserver           # Liga o servidor
uv run manage.py makemigrations      # Cria migrações
uv run manage.py migrate             # Aplica migrações
uv run manage.py gerar_diagramas     # Atualiza o diagrama do banco em doc/diagramas/
uv run pytest                        # Roda os testes
uv run pytest -x --lf                # Só os que falharam, parando no primeiro erro
uv run ruff check .                  # Procura problemas
uv run ruff format .                 # Formata
uv run pyright                       # Confere os tipos
uv add <pacote>                      # Adiciona dependência
uv add --dev <pacote>                # Adiciona dependência de desenvolvimento
```
