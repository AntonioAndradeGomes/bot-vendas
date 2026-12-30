# Painel administrativo (Jazzmin)

O painel do Django usa o tema [Jazzmin](https://django-jazzmin.readthedocs.io/), na versão 4. Ele muda
só a aparência: cadastros, permissões e endereços continuam os do Django. O painel fica em
http://127.0.0.1:8000/admin/.

## Onde fica cada coisa

| Arquivo | O que tem |
|---|---|
| `config/settings.py`, no fim | `JAZZMIN_SETTINGS` (nome, ícones, menu) e `JAZZMIN_UI_TWEAKS` (cores e botões) |
| `static/painel/painel.css` | Ajustes de visual por cima do tema |
| `static/painel/logo.svg` e `icone.png` | Logo do menu e do login, e ícone da aba do navegador |
| `templates/admin/base_site.html` | Tira o rodapé do Jazzmin e entrega os textos de ajuda à página |
| `templates/admin/index.html` | Tira o caminho da página inicial, que repetia o título |
| `locale/pt_BR/LC_MESSAGES/django.po` | Textos que o Jazzmin e o Django deixam em inglês |
| `templates/admin/products/` | Páginas de apagar categoria e marca, com a escolha sobre os produtos |
| `static/painel/marcar-todos.js` | O "Marcar todos" da página de apagar categoria |
| `apps/panel/filters.py` e `templates/admin/multiple_filter.html` | Filtros com várias opções |
| `apps/panel/help.py` | Textos do ícone "i" de ajuda |
| `static/painel/ajuda.js` e `templates/admin/search_form.html` | Colocam o "i" na página e nos filtros |
| `apps/products/admin.py` | Miniatura, preço em reais, imagem atual e exclusão de categoria e marca |
| `apps/history/admin.py` | Página do histórico |
| `tests/test_admin_theme.py` | Testes do tema |

O `"jazzmin"` vem antes do `"django.contrib.admin"` no `INSTALLED_APPS`. Sem essa ordem, o Django usa os
templates originais e o tema não aparece.

## O que foi configurado

- **Nome**: "Administração", sem nome de loja, porque o painel pode vir a atender várias.
- **Logo**: um monograma "BV", de Bot de vendas, que serve para qualquer tipo de produto.
- **Cores**: verde-azulado (`#0f766e`), com menu lateral escuro. O painel segue o modo claro ou escuro do
  aparelho.
- **Página inicial**: quantidade de produtos, categorias e marcas.
- **Busca**: o campo do topo procura produtos. Ele some em telas pequenas; na lista de produtos há outro.
- **Formulários**: tudo em uma página, sem abas, com os botões de salvar sempre visíveis.
- **Filtro de produtos**: aceita várias categorias e várias marcas. Com Cozinha e Banheiro marcadas, entra
  o produto que está em qualquer uma; com uma marca junto, só os dessa marca. "Sem categoria" e "Sem
  marca" também podem ser marcadas.
- **Filtros**: sem o botão "Mostrar contagem", desligado em `config/urls.py` para todas as listas.
- **Lista de produtos**: miniatura da foto, ou um ícone quando não há foto, e preço como `R$ 1.234,50`.
- **Categoria e marca**: a página de cada uma lista os seus produtos, só para consulta. O nome abre o
  produto para editar.
- **Criado por**: a página do produto, da categoria e da marca mostra quem criou. O dado vem do histórico
  do Django (`LogEntry`); para usar em outro cadastro, herde de `CreatedByAdmin`, em
  `apps/products/admin.py`.

## Apagar uma categoria ou uma marca

As regras completas estão em [Catálogo](bot/catalogo.md).

### Categoria

Um produto pode estar em várias categorias ou em nenhuma. Por isso, ao apagar uma categoria, o painel
lista os produtos dela e a pessoa marca quais quer apagar junto.

- Nenhum produto começa marcado: quem só confirma apaga apenas a categoria.
- O produto marcado é apagado de vez, mesmo que também esteja em outra categoria. A coluna "Categorias
  do produto" mostra onde mais ele está.

### Marca

Cada produto tem no máximo uma marca, então a escolha é uma só, para todos: manter os produtos no
cadastro, sem marca (já vem marcado), ou apagar todos de vez.

### Nos dois casos

- Funciona igual ao apagar um item ou vários de uma vez, pela lista.
- Quem não tem permissão para apagar produtos não vê a escolha, e os produtos continuam cadastrados.
- Os produtos apagados ficam registrados no histórico do painel.
- A regra fica em `delete_with_products()`, de `Category.objects` e `Brand.objects`, em
  `apps/products/models.py`. Um `delete()` comum no código nunca apaga produtos.
- As páginas saem do `ProductGroupAdmin`, em `apps/products/admin.py`.

## Ícone de ajuda

O "i" ao lado do título da lista, dos filtros, das colunas e dos campos explica cada um. O texto aparece
ao passar o mouse, ou ao tocar no celular.

- Os textos ficam em `HELP_TEXTS`, no `apps/panel/help.py`, por cadastro e nome do campo ou da coluna. O
  nome vazio é a própria lista, e `filter:nome` vale só para o filtro.
- Sem texto ali, o painel usa o `help_text` do model.
- Ao criar um cadastro, coluna, campo ou filtro no painel, escreva o texto: `tests/panel/test_help.py`
  falha se faltar algum.

## Histórico

O item "Histórico", no menu, lista tudo que foi criado, alterado e apagado pelo painel, inclusive
usuários e grupos. O mais recente vem primeiro, com data e hora, usuário, ação, tipo, item e informações.

- **Filtros**: ação, tipo e usuário, cada um com várias opções, além da navegação por data. A busca procura pelo item ou usuário.
- **Informações**: nas alterações, mostra quais campos mudaram, sem o valor de antes e o de depois.
- **Link**: o nome do item abre a página dele, se ele ainda existir.
- **Só para consulta**: nem o administrador edita ou apaga um registro. Por isso, o painel também recusa
  apagar um usuário que tenha histórico; desmarque "ativo" nele.
- **Quem vê**: administradores e quem tiver a permissão de visualizar registro do histórico.

Usa a tabela `django_admin_log`, que o Django já grava. O que é feito fora do painel, como por um script
ou pelo `createsuperuser`, não aparece. O mesmo vale para o que o bot fizer no futuro, a menos que ele grave o próprio registro.

## Ícones

| Item | Ícone |
|---|---|
| App de produtos | `fas fa-store` |
| Produtos | `fas fa-bag-shopping` |
| Categorias | `fas fa-layer-group` |
| Marcas | `fas fa-tag` |
| Histórico | `fas fa-clock-rotate-left` |
| App de autenticação | `fas fa-shield-halved` |
| Usuários | `fas fa-user` |
| Grupos | `fas fa-users` |

## Como fazer

### Colocar um model novo no painel

1. Registre o model no `admin.py` do app.
2. Escolha um ícone gratuito no [Font Awesome](https://fontawesome.com/search?ic=free).
3. Em `JAZZMIN_SETTINGS["icons"]`, inclua o ícone do model e, se o app for novo, o do app. Sem isso, um
   teste falha.
4. Se quiser, inclua o model em `order_with_respect_to` (ordem no menu) e em `dashboard_counts`
   (contagem na página inicial).

Para mostrar uma imagem na lista, siga o `render_thumbnail`, em `apps/products/admin.py`.

Para um filtro com várias opções, use `("campo", MultipleRelatedFilter)` no `list_filter`, ou herde de
`MultipleSimpleFilter` quando as opções não vêm de uma relação. Os dois ficam em `apps/panel/filters.py`.

### Mudar cores ou logo

- A cor principal é o `primary`, em `JAZZMIN_UI_TWEAKS`. O menu lateral, o login e os links do modo
  escuro têm cores próprias no `painel.css`: mude os dois lugares.
- No CSS, prefira as variáveis do Bootstrap (`var(--bs-border-color)`), que funcionam nos dois modos.
- Para trocar o logo, substitua os arquivos em `static/painel/` com os mesmos nomes. O `icone.png` tem
  64 x 64 pixels.
- Para testar opções na tela, ligue `"show_ui_builder": True` em `JAZZMIN_SETTINGS`. As escolhas valem só
  no seu navegador, até você copiar o código gerado. Desligue depois.

### Traduzir um texto

1. Inclua o texto original (`msgid`) e a tradução (`msgstr`) no `django.po`.
2. Gere o `.mo`, que é o arquivo que o Django lê:

   ```powershell
   uvx --from babel pybabel compile -d locale -D django
   ```

3. Reinicie o servidor e faça o commit dos dois arquivos.

A tradução vale para o projeto inteiro, não só para a tela em que você viu o texto.

## Limites conhecidos

- Os atalhos para leitor de tela, como "Skip to main content", continuam em inglês: estão fixos no
  JavaScript do tema.
- O visual foi conferido com produtos sem foto. Falta conferir com imagens reais.
- Muitos exemplos na internet são do Jazzmin 3. Na versão 4, parte das opções mudou ou é ignorada;
  confira na [documentação oficial](https://django-jazzmin.readthedocs.io/configuration/).
- Ao atualizar o Jazzmin, abra as telas do painel: o `painel.css` depende de nomes de classes do tema.
