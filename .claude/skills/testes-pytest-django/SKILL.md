---
name: testes-pytest-django
description: Padrões de testes com pytest-django, Factory Boy, fixtures e o ciclo TDD. Use ao escrever ou corrigir testes, criar factories, simular WAHA, pagamento ou CEP, e ao começar qualquer funcionalidade ou correção.
---

# Testes com pytest-django

## Ciclo

1. **Vermelho**: escreva o teste da regra e veja falhar pelo motivo certo.
2. **Verde**: escreva o mínimo para passar.
3. **Limpeza**: melhore o código com os testes passando.

Corrigindo um erro, o primeiro passo é um teste que reproduz o erro.

## Organização

```
tests/
├── conftest.py          # Fixtures compartilhadas
├── factories.py         # Dados de teste
└── pedidos/
    ├── test_models.py
    └── test_views.py
```

O nome do teste diz a regra: `test_pix_vencido_cancela_e_mantem_o_carrinho`.

## Exemplo

```python
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.pedidos.models import Pedido
from tests.factories import PedidoFactory

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(("minutos", "vencido"), [(29, False), (31, True)])
def test_pix_vence_em_30_minutos(minutos, vencido):
    pedido = PedidoFactory()
    Pedido.objects.update(criado_em=timezone.now() - timedelta(minutes=minutos))

    assert Pedido.objects.com_pix_vencido().filter(pk=pedido.pk).exists() is vencido


def test_pedido_pago_nao_e_cancelado():
    pedido = PedidoFactory(status=Pedido.Status.EM_PREPARACAO)

    assert pedido.cancelar() is False

    pedido.refresh_from_db()
    assert pedido.status == Pedido.Status.EM_PREPARACAO
```

```python
import factory


class PedidoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "pedidos.Pedido"

    numero = factory.Sequence(lambda n: f"{n:013d}-01")
```

`auto_now_add` ignora o valor passado na criação. Por isso, o exemplo muda a data com `update()`.

## O que testar

- **Conversa**: cada opção do menu, resposta inválida na primeira e na segunda vez, opção que não
  deveria aparecer.
- **Models e querysets**: mudanças de status, totais e limites (exatamente 30 minutos).
- **Views**: código HTTP, método errado, dado de outro cliente, versão com e sem HTMX.
- **Webhooks**: assinatura errada, evento repetido, evento fora de ordem.
- **Forms**: dado válido, inválido e a mensagem de erro.

## Recursos úteis

```python
# HTMX: devolve a parcial
resposta = client.post(url, headers={"HX-Request": "true"})
assert "carrinho/_resumo.html" in [t.name for t in resposta.templates]


# N+1: o número de consultas não cresce com a lista
def test_lista_sem_n_mais_1(client, django_assert_max_num_queries):
    PedidoFactory.create_batch(10)
    with django_assert_max_num_queries(3):
        client.get("/pedidos/")


# transaction.on_commit só roda dentro desta fixture
def test_avisa_depois_de_salvar(django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        ...
```

Para o WAHA, use o canal falso descrito em `integracao-waha`. Para pagamento e CEP, simule a função que
faz a chamada, com `mocker.patch()`. Simule serviços de fora, não o nosso código.

## Comandos

```powershell
uv run pytest                    # Todos
uv run pytest -x --lf            # Só os que falharam, parando no primeiro
uv run pytest -k "pix"           # Pelo nome
uv run pytest tests/pedidos      # Uma pasta
```

## Requisitos

Factory Boy e pytest-mock não vêm instalados: `uv add --dev factory-boy pytest-mock`.
