---
name: modelos-django
description: Padrões de models do Django, com regras de negócio no model, querysets reutilizáveis, consultas sem N+1 e migrações. Use ao criar ou alterar models, otimizar consultas, configurar o painel administrativo ou trabalhar com o banco.
---

# Models do Django

**A regra de negócio fica no model e no queryset; a view só coordena.**

## Exemplo

```python
from datetime import timedelta
from decimal import Decimal
from typing import Self, cast

from django.db import models
from django.utils import timezone

PRAZO_DO_PIX = timedelta(minutes=30)


class PedidoQuerySet(models.QuerySet["Pedido"]):
    def pendentes(self) -> Self:
        return self.filter(status=Pedido.Status.AGUARDANDO_PAGAMENTO)

    def com_pix_vencido(self) -> Self:
        return self.pendentes().filter(criado_em__lte=timezone.now() - PRAZO_DO_PIX)


class Pedido(models.Model):
    class Status(models.TextChoices):
        AGUARDANDO_PAGAMENTO = "aguardando_pagamento", "Aguardando pagamento"
        EM_PREPARACAO = "em_preparacao", "Em preparação"
        SAIU_PARA_ENTREGA = "saiu_para_entrega", "Saiu para entrega"
        ENTREGUE = "entregue", "Entregue"
        CANCELADO = "cancelado", "Cancelado"

    numero = models.CharField("número", max_length=30, unique=True)
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.AGUARDANDO_PAGAMENTO
    )
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    criado_em = models.DateTimeField(auto_now_add=True)
    entregue_em = models.DateTimeField(null=True, blank=True)

    objects = cast("PedidoQuerySet", PedidoQuerySet.as_manager())

    class Meta:
        verbose_name = "pedido"
        ordering = ["-criado_em"]
        indexes = [models.Index(fields=["status", "criado_em"])]

    def __str__(self) -> str:
        return self.numero

    def cancelar(self) -> bool:
        """Cancela se ainda estiver pendente. Devolve False se o status já mudou."""
        alterados = (
            Pedido.objects.pendentes().filter(pk=self.pk).update(status=self.Status.CANCELADO)
        )
        if alterados:
            self.status = self.Status.CANCELADO
        return bool(alterados)
```

O `update()` com filtro é de propósito: se o pagamento for aprovado no mesmo instante, o pedido pago
não é cancelado.

O `cast()` em `objects` não muda nada na execução. Ele faz o Pyright enxergar os métodos do queryset.

## Campos

- Status e tipos: `TextChoices`. Dinheiro: `DecimalField`, nunca `FloatField`.
- Texto opcional: `blank=True, default=""`. Relação opcional: `null=True, blank=True`.
- `verbose_name` em português, porque aparece no painel.
- Copie para o pedido o que não pode mudar depois: preço, nome do produto e endereço de entrega.
- `on_delete=PROTECT` para o que faz parte do histórico. `CASCADE` só para o que não existe sozinho.
- Regra que o banco consegue garantir vira `constraints` (`UniqueConstraint`, `CheckConstraint`).

## Consultas

| Preciso de | Uso |
|---|---|
| Uma relação direta (`ForeignKey`) | `select_related()` |
| Muitos itens ou relação inversa | `prefetch_related()` |
| Saber se existe | `.exists()` |
| Contar | `.count()` |
| Somar ou contar por objeto | `.annotate()` |
| Somar tudo | `.aggregate()` |
| Alterar um número sem corrida | `update(estoque=F("estoque") - 1)` |

Encadeie métodos do queryset em vez de repetir filtros nas views.

Quando duas requisições podem mexer no mesmo registro, use `select_for_update()` dentro de
`transaction.atomic()`. O SQLite ignora esse bloqueio; ele só vale no Postgres.

## Painel administrativo

- A loja cadastra os produtos ali. Configure `list_display`, `list_filter` e `search_fields`.
- Use `list_select_related` para não gerar N+1 na listagem.
- Itens do pedido entram como `TabularInline`. Campos calculados ficam em `readonly_fields`.
- Mudança de status que envia aviso passa pelo método do model, não pela edição livre do campo.

## Migrações

1. Rode `uv run manage.py makemigrations` e leia o arquivo gerado.
2. Rode `uv run manage.py migrate`.
3. Para mudar dados, use `makemigrations --empty <app>`, com `apps.get_model()` e a operação inversa.
4. Não altere migração que já entrou na `develop` ou na `main`. Crie outra.

## Diagrama do banco

`doc/diagramas/banco-de-dados.excalidraw` reúne classes, ER e tabelas, com as do Django. Depois de
criar, alterar ou apagar um model e rodar as migrações:

1. Rode `uv run manage.py gerar_diagramas`. O hook já roda ao editar um `models.py`, mas não vê
   mudanças feitas pelo terminal, exclusões nem apps novos no `INSTALLED_APPS`.
2. Confira se o model aparece nas três áreas.
3. Inclua o arquivo no mesmo commit do model.

Não edite o arquivo à mão: ele é gerado de novo a cada mudança. Anotações ficam em outro arquivo.

## Evite

- Conta ou regra dentro da view ou do template.
- Signals para algo que você controla dos dois lados. Chame a função direto.
- Acessar relação dentro de um laço sem `select_related()` ou `prefetch_related()`.

Combina com `testes-pytest-django` e, para o que roda sozinho, `tarefas-segundo-plano`.
