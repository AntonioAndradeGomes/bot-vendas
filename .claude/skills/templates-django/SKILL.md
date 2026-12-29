---
name: templates-django
description: Padrões de templates do Django, com herança, parciais, componentes, tags e filtros. Use ao criar ou organizar páginas do catálogo, do carrinho e do pedido, ou componentes reutilizáveis.
---

# Templates do Django

## Organização

```
templates/
├── base.html            # Estrutura comum a todas as páginas
├── componentes/         # Botão, cartão, aviso
└── <app>/
    ├── lista.html       # Página inteira, estende base.html
    ├── detalhe.html
    └── _lista.html      # Parcial, usada pela página e pelo HTMX
```

- Página inteira: `lista.html`. Parcial: `_lista.html`, com `_` na frente.
- A pasta `templates/` precisa estar em `TEMPLATES[0]["DIRS"]`, no `config/settings.py`.

## Herança

O `base.html` define os blocos `titulo`, `conteudo`, `css_extra` e `js_extra`.

```html
{% extends "base.html" %}

{% block titulo %}Catálogo | {{ block.super }}{% endblock %}

{% block conteudo %}
  <div id="produtos">{% include "catalogo/_lista.html" %}</div>
{% endblock %}
```

## Parciais e componentes

Passe só o que o componente usa:

```html
{% include "componentes/_botao.html" with texto="Confirmar pedido" only %}
```

Toda lista trata o caso vazio:

```html
{% for item in itens %}
  {% include "carrinho/_item.html" with item=item only %}
{% empty %}
  <p>Seu carrinho está vazio.</p>
{% endfor %}
```

## Tags e filtros próprios

Ficam em `apps/<app>/templatetags/`, com um `__init__.py`.

- **Filtro**: transforma um valor. Preço em reais é o caso mais comum aqui.
- **`inclusion_tag`**: desenha um pedaço de página com lógica própria.
- **`simple_tag`**: devolve um texto calculado.

## O cliente chega pelo celular

- O link abre dentro do WhatsApp. Monte primeiro para tela pequena.
- Use botões grandes e poucas imagens pesadas (`loading="lazy"`, com `width` e `height`).
- Associe cada `<label>` ao seu campo e escreva `alt` nas fotos dos produtos.
- Mostre valores como `R$ 29,90` e datas no fuso do Brasil.

## Evite

- Regra no template. Use `{% if pedido.pode_ser_pago %}`, não uma comparação longa de status.
- Endereço escrito à mão. Use `{% url "pedidos:detalhe" numero=pedido.numero %}`.
- `|safe` em texto que veio de um usuário.
- Estilo direto na tag.

Combina com `padroes-htmx` e `formularios-django`.
