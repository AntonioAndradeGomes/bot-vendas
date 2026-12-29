---
name: formularios-django
description: Padrões de formulários do Django, com ModelForm, validação, métodos clean, formsets e envio por HTMX. Use ao criar formulários, validar dados digitados ou tratar o envio de um formulário no site.
---

# Formulários do Django

- Use `ModelForm` quando houver model.
- A validação fica no form, nunca na view.
- Todo erro aparece para o usuário.

## Validação

**Um campo** (`clean_<campo>`): limpa, valida e devolve o valor.

```python
class EnderecoForm(forms.ModelForm):
    class Meta:
        model = Endereco
        fields = ["cep", "rua", "numero", "complemento", "referencia"]

    def clean_cep(self) -> str:
        cep = re.sub(r"\D", "", self.cleaned_data["cep"])
        if len(cep) != 8:
            raise forms.ValidationError("Digite um CEP com 8 números.")
        return cep
```

**Vários campos** (`clean`): chame `super().clean()` primeiro e use `self.add_error(campo, mensagem)`.

A conversa do bot valida os mesmos dados. Coloque a regra em uma função (`validar_cep`) e use nos dois
lugares.

## Na view

```python
@require_http_methods(["GET", "POST"])
def editar_quantidade(request: HttpRequest, pk: int) -> HttpResponse:
    item = get_object_or_404(ItemCarrinho, pk=pk, carrinho=carrinho_da_sessao(request))
    form = QuantidadeForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("carrinho:detalhe")
    return render(request, "carrinho/quantidade.html", {"form": form})
```

- Filtre pelo dono do dado, como em `carrinho=...`. Receber só o `pk` deixa um cliente mexer no
  carrinho de outro.
- Use `form.save(commit=False)` para preencher um campo que não vem do usuário.
- Nunca aceite preço nem total vindos do formulário. Calcule no servidor.
- Para o envio por HTMX, veja `padroes-htmx`.

## No template

- Mostre `form.non_field_errors` e os erros de cada campo.
- Inclua `{% csrf_token %}` em todo formulário com POST.
- Use o tipo certo de campo no celular: `inputmode="numeric"` para CEP e quantidade.

## Formsets

Use `inlineformset_factory` para editar itens ligados a um objeto. Valide os dois:
`form.is_valid() and formset.is_valid()`.

## Evite

- Redirecionar sem olhar `is_valid()`.
- Esquecer o `commit=False` quando falta preencher um campo obrigatório.
- `fields = "__all__"`, que expõe campos novos sem querer.
