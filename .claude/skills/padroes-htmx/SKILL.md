---
name: padroes-htmx
description: Padrões de HTMX com Django, com parciais, atributos hx-*, cabeçalhos de resposta e atualização da página sem recarregar. Use ao criar telas dinâmicas, como adicionar ao carrinho, mudar quantidade ou filtrar produtos.
---

# HTMX com Django

- O servidor devolve HTML, não JSON.
- A resposta do HTMX é uma parcial (`_carrinho.html`), nunca a página inteira.
- A página funciona sem JavaScript; o HTMX melhora a experiência.

## View

A mesma view atende os dois casos:

```python
@require_POST
def adicionar_ao_carrinho(request: HttpRequest, produto_id: int) -> HttpResponse:
    produto = get_object_or_404(Produto.objects.disponiveis(), pk=produto_id)
    carrinho = carrinho_da_sessao(request)
    carrinho.adicionar(produto)

    if request.headers.get("HX-Request"):
        resposta = render(request, "carrinho/_resumo.html", {"carrinho": carrinho})
        resposta["HX-Trigger"] = "carrinhoAtualizado"
        return resposta
    return redirect("carrinho:detalhe")
```

Se a mesma URL devolve página ou parcial, adicione `Vary: HX-Request` (`patch_vary_headers`), para o
navegador não guardar uma no lugar da outra.

## Template

```html
<button
  hx-post="{% url 'carrinho:adicionar' produto.pk %}"
  hx-target="#resumo-carrinho"
  hx-indicator="#carregando"
  hx-disabled-elt="this">
  Adicionar
</button>
```

O `hx-disabled-elt` evita que dois toques adicionem o produto duas vezes.

## CSRF

Configure uma vez no `base.html`. Assim, todo pedido do HTMX leva o token:

```html
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
```

O formulário comum, sem HTMX, continua precisando de `{% csrf_token %}`.

## Formulário com erro

Devolva a parcial do formulário com os erros. Por padrão, o HTMX 2 não troca o conteúdo em respostas
4xx e 5xx. Escolha uma forma e use em todo o projeto: responder 200 com os erros, ou responder 422 e
liberar esse código na configuração `htmx.config.responseHandling`.

Trate também a falha de rede e o erro 500, com um ouvinte de `htmx:responseError` e `htmx:sendError`
que mostra um aviso.

## Cabeçalhos de resposta

| Cabeçalho | Para que serve |
|---|---|
| `HX-Trigger` | Avisar outra parte da página, como o contador do carrinho |
| `HX-Redirect` | Ir para outra página depois da ação |
| `HX-Retarget` e `HX-Reswap` | Mudar onde e como o conteúdo entra |
| `HX-Refresh` | Recarregar tudo |

O contador ouve o evento assim:

```html
<span hx-get="{% url 'carrinho:contador' %}" hx-trigger="carrinhoAtualizado from:body"></span>
```

## Evite

- Pedido sem indicador de carregamento.
- `hx-get` para algo que altera dados. Use `hx-post` ou `hx-delete`.
- Parcial que acessa relações sem `select_related()`.

Teste com o cabeçalho `HX-Request`; veja `testes-pytest-django`.
