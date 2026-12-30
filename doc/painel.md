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
| `templates/admin/base_site.html` | Tira o rodapé do Jazzmin |
| `templates/admin/index.html` | Tira o caminho da página inicial, que repetia o título |
| `locale/pt_BR/LC_MESSAGES/django.po` | Textos que o Jazzmin e o Django deixam em inglês |
| `apps/products/admin.py` | Miniatura, preço em reais e imagem atual |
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
- **Filtros**: sem o botão "Mostrar contagem", desligado em `config/urls.py` para todas as listas.
- **Lista de produtos**: miniatura da foto, ou um ícone quando não há foto, e preço como `R$ 1.234,50`.
- **Categoria e marca**: a página de cada uma lista os seus produtos, só para consulta. O nome abre o
  produto para editar.

## Ícones

| Item | Ícone |
|---|---|
| App de produtos | `fas fa-store` |
| Produtos | `fas fa-bag-shopping` |
| Categorias | `fas fa-layer-group` |
| Marcas | `fas fa-tag` |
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
